using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Automation;

// One process per request. Only the caller's pipe receives text, on success.
static class Capture
{
    const int MaxLength = 100000;
    const int FocusChanged = 2, Protected = 3, Unsupported = 4;
    const int NoSelection = 5, Empty = 6, TooLong = 7;
    static readonly Stopwatch Clock = Stopwatch.StartNew();

    // Report entry into each call so a killed helper still identifies the stall.
    static void Stage(string name)
    {
        Console.Error.WriteLine("{0} {1}", name, Clock.ElapsedMilliseconds);
    }

    [DllImport("user32.dll")]
    static extern IntPtr GetForegroundWindow();

    [MTAThread]
    static int Main(string[] args)
    {
        long hwnd;
        if (args.Length != 2 || (args[0] != "selection" && args[0] != "document")
            || !long.TryParse(args[1], out hwnd) || hwnd <= 0)
            return Unsupported;

        try
        {
            Stage("start");
            return Read(new IntPtr(hwnd), args[0] == "selection");
        }
        catch (Exception)
        {
            // The control may disappear or its provider may fail. Neither
            // provider exceptions nor partial text belong in diagnostics.
            return Unsupported;
        }
    }

    static int Read(IntPtr window, bool selection)
    {
        if (GetForegroundWindow() != window) return FocusChanged;
        Stage("focus");
        // Batch the three cross-process properties per ancestor. Each request
        // uses fresh metadata, and never caches selected or document text.
        var fields = new CacheRequest { TreeFilter = Automation.RawViewCondition };
        fields.Add(AutomationElement.IsPasswordProperty);
        fields.Add(AutomationElement.ControlTypeProperty);
        fields.Add(AutomationElement.NativeWindowHandleProperty);
        AutomationElement focus;
        using (fields.Activate())
            focus = AutomationElement.FocusedElement;
        if (focus == null) return Unsupported;

        // Walk *up* to the nearest editor or document and establish ownership
        // before requesting text. Never scan siblings, other pages or tabs.
        AutomationElement target = null;
        Stage("ancestors");
        var current = focus;
        for (int depth = 0; current != null && depth < 64; ++depth)
        {
            if (current.Cached.IsPassword) return Protected;
            var type = current.Cached.ControlType;
            if (target == null && (type == ControlType.Edit || type == ControlType.Document))
                target = current;
            if (current.Cached.NativeWindowHandle == window.ToInt64())
                return ReadTarget(window, focus, target, selection);
            current = TreeWalker.RawViewWalker.GetParent(current, fields);
        }
        return Unsupported;
    }

    static int ReadTarget(IntPtr window, AutomationElement focus, AutomationElement target, bool selection)
    {
        object pattern;
        Stage("pattern");
        if (GetForegroundWindow() != window) return FocusChanged;
        if (target == null || !target.TryGetCurrentPattern(TextPattern.Pattern, out pattern))
            return Unsupported;
        if (focus.Current.IsPassword || target.Current.IsPassword) return Protected;
        if (GetForegroundWindow() != window) return FocusChanged;

        var text = (TextPattern)pattern;
        string value;
        if (selection)
        {
            Stage("selection");
            var ranges = text.GetSelection();
            if (ranges == null || ranges.Length != 1) return NoSelection;
            Stage("text");
            value = ranges[0].GetText(MaxLength + 1);
        }
        else
        {
            Stage("document");
            value = text.DocumentRange.GetText(MaxLength + 1);
        }

        Stage("verify");
        if (GetForegroundWindow() != window || !Automation.Compare(focus, AutomationElement.FocusedElement)
            || GetForegroundWindow() != window)
            return FocusChanged;
        if (value == null || value.Length == 0) return selection ? NoSelection : Empty;
        if (value.Length > MaxLength) return TooLong;
        var bytes = Encoding.UTF8.GetBytes(value);
        using (var output = Console.OpenStandardOutput())
            output.Write(bytes, 0, bytes.Length);
        Stage("complete");
        return 0;
    }
}
