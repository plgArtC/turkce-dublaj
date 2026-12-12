// proccap.exe <pid>  -> stdout: raw PCM 16 kHz mono s16le of that process tree (Windows 10 2004+)
using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;

static class P
{
    [StructLayout(LayoutKind.Sequential)]
    struct WAVEFORMATEX { public ushort wFormatTag, nChannels; public uint nSamplesPerSec, nAvgBytesPerSec; public ushort nBlockAlign, wBitsPerSample, cbSize; }

    [StructLayout(LayoutKind.Sequential)]
    struct ACT_PARAMS { public int ActivationType; public uint TargetProcessId; public int ProcessLoopbackMode; }

    [StructLayout(LayoutKind.Sequential)]
    struct PROPVARIANT { public ushort vt, r1, r2, r3; public uint cbSize; public uint pad; public IntPtr pBlobData; }

    [ComImport, Guid("72A22D78-CDE4-431D-B8CC-843A71199B6D"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IActivateAudioInterfaceAsyncOperation { void GetActivateResult(out int hr, [MarshalAs(UnmanagedType.IUnknown)] out object iface); }

    [ComImport, Guid("41D949AB-9862-444A-80F6-C261334DA5EB"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IActivateAudioInterfaceCompletionHandler { void ActivateCompleted(IActivateAudioInterfaceAsyncOperation op); }

    [ComImport, Guid("94ea2b94-e9cc-49e0-c0ff-ee64ca8f5b90"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IAgileObject { }

    [ComImport, Guid("1CB9AD4C-DBFA-4c32-B178-C2F568A703B2"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IAudioClient
    {
        [PreserveSig] int Initialize(int shareMode, uint flags, long dur, long period, IntPtr fmt, IntPtr session);
        [PreserveSig] int GetBufferSize(out uint n);
        [PreserveSig] int GetStreamLatency(out long l);
        [PreserveSig] int GetCurrentPadding(out uint p);
        [PreserveSig] int IsFormatSupported(int m, IntPtr f, out IntPtr c);
        [PreserveSig] int GetMixFormat(out IntPtr f);
        [PreserveSig] int GetDevicePeriod(out long a, out long b);
        [PreserveSig] int Start();
        [PreserveSig] int Stop();
        [PreserveSig] int Reset();
        [PreserveSig] int SetEventHandle(IntPtr h);
        [PreserveSig] int GetService(ref Guid riid, [MarshalAs(UnmanagedType.IUnknown)] out object svc);
    }

    [ComImport, Guid("C8ADBD64-E71E-48a0-A4DE-185C395CD317"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IAudioCaptureClient
    {
        [PreserveSig] int GetBuffer(out IntPtr data, out uint frames, out uint flags, out ulong pos, out ulong qpc);
        [PreserveSig] int ReleaseBuffer(uint frames);
        [PreserveSig] int GetNextPacketSize(out uint frames);
    }

    [ClassInterface(ClassInterfaceType.None)]
    class Handler : IActivateAudioInterfaceCompletionHandler, IAgileObject
    {
        public readonly ManualResetEvent Done = new ManualResetEvent(false);
        public IActivateAudioInterfaceAsyncOperation Op;
        public void ActivateCompleted(IActivateAudioInterfaceAsyncOperation op) { Op = op; Done.Set(); }
    }

    [DllImport("Mmdevapi.dll", ExactSpelling = true, PreserveSig = false)]
    static extern void ActivateAudioInterfaceAsync([MarshalAs(UnmanagedType.LPWStr)] string path, ref Guid riid, IntPtr prm, IActivateAudioInterfaceCompletionHandler h, out IActivateAudioInterfaceAsyncOperation op);

    [MTAThread]
    static int Main(string[] args)
    {
        if (args.Length < 1) { Console.Error.WriteLine("usage: proccap <pid>"); return 2; }
        uint pid = uint.Parse(args[0]);
        try { return Run(pid); }
        catch (Exception e) { Console.Error.WriteLine("ERR " + e.Message); return 1; }
    }

    static int Run(uint pid)
    {
        var ap = new ACT_PARAMS { ActivationType = 1, TargetProcessId = pid, ProcessLoopbackMode = 0 };
        IntPtr pAp = Marshal.AllocHGlobal(Marshal.SizeOf<ACT_PARAMS>()); Marshal.StructureToPtr(ap, pAp, false);
        var pv = new PROPVARIANT { vt = 65, cbSize = (uint)Marshal.SizeOf<ACT_PARAMS>(), pBlobData = pAp };
        IntPtr pPv = Marshal.AllocHGlobal(Marshal.SizeOf<PROPVARIANT>()); Marshal.StructureToPtr(pv, pPv, false);

        var h = new Handler();
        Guid iidAC = typeof(IAudioClient).GUID;
        ActivateAudioInterfaceAsync("VAD\\Process_Loopback", ref iidAC, pPv, h, out var op);
        if (!h.Done.WaitOne(5000)) throw new Exception("activation timeout");
        h.Op.GetActivateResult(out int hr, out object o);
        if (hr != 0) throw new Exception("activate hr=0x" + hr.ToString("X"));
        var ac = (IAudioClient)o;

        var wf = new WAVEFORMATEX { wFormatTag = 1, nChannels = 1, nSamplesPerSec = 16000, wBitsPerSample = 16, nBlockAlign = 2, nAvgBytesPerSec = 32000, cbSize = 0 };
        IntPtr pWf = Marshal.AllocHGlobal(Marshal.SizeOf<WAVEFORMATEX>()); Marshal.StructureToPtr(wf, pWf, false);
        const uint LOOPBACK = 0x00020000, AUTOCONVERT = 0x80000000, SRCQ = 0x08000000;
        hr = ac.Initialize(0, LOOPBACK | AUTOCONVERT | SRCQ, 2000000, 0, pWf, IntPtr.Zero);
        if (hr != 0) throw new Exception("init hr=0x" + hr.ToString("X"));
        Guid iidCap = typeof(IAudioCaptureClient).GUID;
        hr = ac.GetService(ref iidCap, out object co); if (hr != 0) throw new Exception("svc hr=0x" + hr.ToString("X"));
        var cap = (IAudioCaptureClient)co;
        hr = ac.Start(); if (hr != 0) throw new Exception("start hr=0x" + hr.ToString("X"));
        Console.Error.WriteLine("OK");

        var outp = Console.OpenStandardOutput();
        byte[] buf = new byte[64000];
        while (true)
        {
            Thread.Sleep(10);
            while (cap.GetNextPacketSize(out uint n) == 0 && n > 0)
            {
                if (cap.GetBuffer(out IntPtr data, out uint frames, out uint flags, out _, out _) != 0) break;
                int bytes = (int)frames * 2;
                if (bytes > buf.Length) buf = new byte[bytes];
                if ((flags & 2) != 0) Array.Clear(buf, 0, bytes); else Marshal.Copy(data, buf, 0, bytes);
                cap.ReleaseBuffer(frames);
                try { outp.Write(buf, 0, bytes); outp.Flush(); } catch (IOException) { return 0; }
            }
        }
    }
}
