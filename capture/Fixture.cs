using System;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using System.Windows.Forms;

// Opt-in desktop tests only. Never use an operator's existing application.
static class Fixture
{
    [DllImport("user32.dll")]
    static extern IntPtr GetForegroundWindow();

    [STAThread]
    static void Main()
    {
        var form = new Form { Text = "Talk to Me capture test", Width = 350, Height = 115 };
        var edit = new TextBox {
            Dock = DockStyle.Fill, Multiline = true,
            Text = "Focus this test window to start."
        };
        form.Controls.Add(edit);
        // Wait for activation instead of trying to override foreground policy.
        form.Shown += async delegate {
            while (GetForegroundWindow() != form.Handle)
                await Task.Delay(100);
            while (true)
            {
                string scenario = await Task.Run(() => Console.ReadLine());
                if (scenario == null) break;
                edit.Multiline = scenario != "password";
                edit.UseSystemPasswordChar = scenario == "password";
                edit.Text = scenario == "long" ? new string('a', 100001) : "First caf\u00e9.\r\nSecond.";
                edit.Focus();
                edit.Select(6, scenario == "caret" ? 0 : 4);
                Console.WriteLine(form.Handle.ToInt64());
            }
            form.Close();
        };
        var timer = new Timer { Interval = 30000 };
        timer.Tick += delegate { form.Close(); };
        timer.Start();
        Application.Run(form);
    }
}
