using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Runtime.InteropServices;

internal static class Installer
{
    [DllImport("user32.dll", CharSet = CharSet.Auto, SetLastError = true)]
    private static extern IntPtr SendMessageTimeout(IntPtr hWnd, uint msg, UIntPtr wParam,
        string lParam, uint flags, uint timeout, out UIntPtr result);

    private static string ResourceText(string name)
    {
        using (Stream stream = Assembly.GetExecutingAssembly().GetManifestResourceStream(name))
        using (StreamReader reader = new StreamReader(stream, Encoding.UTF8))
            return reader.ReadToEnd().Trim();
    }

    private static int Main(string[] args)
    {
        try
        {
            string name = ResourceText("appname");
            bool custom = args.Length == 2 && args[0] == "--target";
            if (args.Length != 0 && !custom)
            {
                Console.Error.WriteLine("Usage: Setup.exe [--target DIRECTORY]");
                return 2;
            }
            string target = Path.GetFullPath(custom ? args[1] :
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", name));
            Directory.CreateDirectory(target);
            string prefix = target.TrimEnd(Path.DirectorySeparatorChar) + Path.DirectorySeparatorChar;
            using (Stream stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload"))
            using (ZipArchive zip = new ZipArchive(stream, ZipArchiveMode.Read))
            {
                foreach (ZipArchiveEntry entry in zip.Entries)
                {
                    string destination = Path.GetFullPath(Path.Combine(target, entry.FullName));
                    if (!destination.StartsWith(prefix, StringComparison.OrdinalIgnoreCase))
                        throw new InvalidDataException("Invalid payload path.");
                    if (entry.FullName.EndsWith("/")) { Directory.CreateDirectory(destination); continue; }
                    Directory.CreateDirectory(Path.GetDirectoryName(destination));
                    using (Stream input = entry.Open())
                    using (FileStream output = File.Create(destination)) input.CopyTo(output);
                }
            }
            if (!custom)
            {
                string path = Environment.GetEnvironmentVariable("Path", EnvironmentVariableTarget.User) ?? "";
                bool exists = false;
                foreach (string item in path.Split(';'))
                    if (String.Equals(item.Trim().TrimEnd('\\'), target.TrimEnd('\\'), StringComparison.OrdinalIgnoreCase)) exists = true;
                if (!exists)
                {
                    string updated = path.TrimEnd(';') + (path.Length == 0 ? "" : ";") + target;
                    Environment.SetEnvironmentVariable("Path", updated, EnvironmentVariableTarget.User);
                    UIntPtr result;
                    SendMessageTimeout(new IntPtr(0xffff), 0x001A, UIntPtr.Zero, "Environment", 2, 5000, out result);
                }
            }
            Console.WriteLine(name + " installed to " + target);
            if (!custom) Console.WriteLine("Open a new terminal to use the command.");
            return 0;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine("Installation failed: " + ex.Message);
            return 1;
        }
    }
}
