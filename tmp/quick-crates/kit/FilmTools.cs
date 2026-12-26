using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

public static class Win
{
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
    delegate bool EnumProc(IntPtr h, IntPtr p);
    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr p);
    [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr w, EnumProc f, IntPtr p);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int w, int hh, uint flags);
    [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr c);

    static string Describe(IntPtr h)
    {
        RECT r; GetWindowRect(h, out r);
        var t = new StringBuilder(200); GetWindowText(h, t, 200);
        var c = new StringBuilder(200); GetClassName(h, c, 200);
        return h + " vis=" + IsWindowVisible(h) + " " + r.L + "," + r.T + " " + (r.R - r.L) + "x" + (r.B - r.T) + " [" + c + "] " + t;
    }
    public static List<string> Windows(uint pid, bool children)
    {
        var list = new List<string>();
        EnumWindows((h, p) => {
            uint q; GetWindowThreadProcessId(h, out q);
            if (q == pid && IsWindowVisible(h)) {
                list.Add(Describe(h));
                if (children) EnumChildWindows(h, (k, p2) => { list.Add("  " + Describe(k)); return true; }, IntPtr.Zero);
            }
            return true;
        }, IntPtr.Zero);
        return list;
    }
}

// Records the sound of one process and its children to a WAV file.
public static class ProcessSound
{
    [ComImport, Guid("41D949AB-9862-444A-80F6-C261334DA5EB"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IHandler { void ActivateCompleted(IOperation op); }
    [ComImport, Guid("72A22D78-CDE4-431D-B8CC-843A71199B6D"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IOperation { void GetActivateResult(out int hr, [MarshalAs(UnmanagedType.IUnknown)] out object unk); }
    [ComImport, Guid("94EA2B94-E9CC-49E0-C0FF-EE64CA8F5B90"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IAgile { }
    [ComImport, Guid("1CB9AD4C-DBFA-4C32-B178-C2F568A703B2"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IAudioClient
    {
        [PreserveSig] int Initialize(int mode, uint flags, long duration, long period, IntPtr format, IntPtr session);
        [PreserveSig] int GetBufferSize(out uint n);
        [PreserveSig] int GetStreamLatency(out long n);
        [PreserveSig] int GetCurrentPadding(out uint n);
        [PreserveSig] int IsFormatSupported(int mode, IntPtr f, out IntPtr c);
        [PreserveSig] int GetMixFormat(out IntPtr f);
        [PreserveSig] int GetDevicePeriod(out long a, out long b);
        [PreserveSig] int Start();
        [PreserveSig] int Stop();
        [PreserveSig] int Reset();
        [PreserveSig] int SetEventHandle(IntPtr h);
        [PreserveSig] int GetService(ref Guid id, [MarshalAs(UnmanagedType.IUnknown)] out object o);
    }
    [ComImport, Guid("C8ADBD64-E71E-48A0-A4DE-185C395CD317"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface ICapture
    {
        [PreserveSig] int GetBuffer(out IntPtr data, out uint frames, out uint flags, out ulong pos, out ulong qpc);
        [PreserveSig] int ReleaseBuffer(uint frames);
        [PreserveSig] int GetNextPacketSize(out uint frames);
    }
    class Handler : IHandler, IAgile
    {
        public ManualResetEvent Ready = new ManualResetEvent(false);
        public int Hr; public object Client;
        public void ActivateCompleted(IOperation op) { op.GetActivateResult(out Hr, out Client); Ready.Set(); }
    }
    [DllImport("Mmdevapi.dll", CharSet = CharSet.Unicode, PreserveSig = true)]
    static extern int ActivateAudioInterfaceAsync(string path, ref Guid iid, IntPtr args, IHandler handler, out IOperation op);

    static void Check(int hr, string what) { if (hr < 0) throw new Exception(what + " failed: 0x" + hr.ToString("X8")); }

    // The gain undoes a low volume in the Windows mixer: 100 for 1%. The sound is taken as 32-bit float, so nothing gets lost.
    public static string Record(uint pid, double seconds, string path, float gain = 1)
    {
        string result = null; Exception error = null;
        var t = new Thread(() => { try { result = Run(pid, seconds, path, gain); } catch (Exception e) { error = e; } });
        t.SetApartmentState(ApartmentState.MTA); t.Start(); t.Join();
        return error != null ? "ERROR " + error.Message : result;
    }
    static string Run(uint pid, double seconds, string path, float gain)
    {
        IntPtr blob = Marshal.AllocHGlobal(12);
        Marshal.WriteInt32(blob, 0, 1); Marshal.WriteInt32(blob, 4, (int)pid); Marshal.WriteInt32(blob, 8, 0);
        IntPtr pv = Marshal.AllocHGlobal(24);
        for (int i = 0; i < 24; i++) Marshal.WriteByte(pv, i, 0);
        Marshal.WriteInt16(pv, 0, 65); Marshal.WriteInt32(pv, 8, 12); Marshal.WriteIntPtr(pv, 16, blob);
        var iid = new Guid("1CB9AD4C-DBFA-4C32-B178-C2F568A703B2");
        var handler = new Handler(); IOperation op;
        Check(ActivateAudioInterfaceAsync("VAD\\Process_Loopback", ref iid, pv, handler, out op), "Activate");
        if (!handler.Ready.WaitOne(5000)) throw new Exception("Activate timed out");
        Check(handler.Hr, "Activation");
        var client = (IAudioClient)handler.Client;
        IntPtr fmt = Marshal.AllocHGlobal(18);
        Marshal.WriteInt16(fmt, 0, 3); Marshal.WriteInt16(fmt, 2, 2); Marshal.WriteInt32(fmt, 4, 48000);
        Marshal.WriteInt32(fmt, 8, 384000); Marshal.WriteInt16(fmt, 12, 8); Marshal.WriteInt16(fmt, 14, 32); Marshal.WriteInt16(fmt, 16, 0);
        Check(client.Initialize(0, 0x00020000 | 0x00040000, 2000000, 0, fmt, IntPtr.Zero), "Initialize");
        var signal = new AutoResetEvent(false);
        Check(client.SetEventHandle(signal.SafeWaitHandle.DangerousGetHandle()), "SetEventHandle");
        var cid = new Guid("C8ADBD64-E71E-48A0-A4DE-185C395CD317"); object o;
        Check(client.GetService(ref cid, out o), "GetService");
        var cap = (ICapture)o;
        long total = 0; int peak = 0; double sum = 0;
        using (var w = new BinaryWriter(File.Create(path)))
        {
            w.Write(new byte[44]);
            Check(client.Start(), "Start");
            var clock = System.Diagnostics.Stopwatch.StartNew();
            while (clock.Elapsed.TotalSeconds < seconds)
            {
                signal.WaitOne(100);
                uint n;
                while (cap.GetNextPacketSize(out n) >= 0 && n > 0)
                {
                    IntPtr data; uint flags; ulong a, b;
                    if (cap.GetBuffer(out data, out n, out flags, out a, out b) < 0) break;
                    var buf = new byte[n * 4];
                    if ((flags & 2) == 0) { var f = new float[n * 2]; Marshal.Copy(data, f, 0, f.Length); for (int i = 0; i < f.Length; i++) { short v = (short)Math.Max(-32767, Math.Min(32767, Math.Round(f[i] * gain * 32767))); buf[i * 2] = (byte)v; buf[i * 2 + 1] = (byte)(v >> 8); } }
                    cap.ReleaseBuffer(n);
                    w.Write(buf); total += n;
                    for (int i = 0; i < buf.Length; i += 2) { int s = Math.Abs((int)BitConverter.ToInt16(buf, i)); if (s > peak) peak = s; sum += (double)s * s; }
                }
            }
            client.Stop();
            int bytes = (int)(total * 4);
            w.Seek(0, SeekOrigin.Begin);
            w.Write(Encoding.ASCII.GetBytes("RIFF")); w.Write(36 + bytes); w.Write(Encoding.ASCII.GetBytes("WAVEfmt ")); w.Write(16);
            w.Write((short)1); w.Write((short)2); w.Write(48000); w.Write(192000); w.Write((short)4); w.Write((short)16);
            w.Write(Encoding.ASCII.GetBytes("data")); w.Write(bytes);
        }
        double rms = total > 0 ? Math.Sqrt(sum / (total * 2)) : 0;
        return "seconds=" + (total / 48000.0).ToString("0.00") + " peak=" + peak + " rms=" + rms.ToString("0.0");
    }
}
