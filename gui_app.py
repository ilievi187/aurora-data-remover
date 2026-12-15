#!/usr/bin/env python3
"""
Fuck Data Brokers — GUI
A Tkinter front-end for the fuck_data_brokers tool. No third-party dependencies:
it drives the same package the CLI uses, so it works on Windows, Linux and macOS
with nothing but Python's standard library (tkinter ships with Python).

Run it:
    python gui_app.py            (or pythonw / pythonw.exe on Windows)

Everything stays on your computer, exactly like the command-line tool.
"""

import os
import sys
import threading
import webbrowser
from pathlib import Path

import tkinter as tk
from tkinter import ttk, messagebox

# Make the bundled package importable no matter where this file is launched from.
SRC = Path(__file__).resolve().parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import importlib as _importlib

# In a PyInstaller bundle the name may resolve to the root shim; load the real
# package explicitly so the frozen app never trips over it.
_fdb = _importlib.import_module("fuck_data_brokers")
if not hasattr(_fdb, "__path__"):
    _fdb = sys.modules["fuck_data_brokers"]

# A package only carries its submodules as attributes once they have been
# imported. The frozen app never imports them on its own, so ask for each one
# explicitly; without this the lines below raise AttributeError at startup.
for _mod in ("addresses", "formcheck", "inbound", "laws", "pages", "person",
             "records", "replies", "roster", "storage", "tracker"):
    _importlib.import_module("fuck_data_brokers." + _mod)

addresses = _fdb.addresses
formcheck = _fdb.formcheck
inbound = _fdb.inbound
laws = _fdb.laws
pages = _fdb.pages
person = _fdb.person
records = _fdb.records
replies = _fdb.replies
roster = _fdb.roster
storage = _fdb.storage
tracker = _fdb.tracker

DONATE_URL = "https://www.buymeacoffee.com/aurorauap"

# Place key -> the label people recognise, for the dropdown.
PLACE_OPTIONS = [(key, label) for key, (label, _law) in laws.PLACES.items()]
PLACE_BY_LABEL = {label: key for key, (label, _law) in laws.PLACES.items()}


class App:
    def __init__(self, root):
        self.root = root
        self.state = storage.load()
        root.title("Fuck Data Brokers")
        root.geometry("880x640")
        root.minsize(720, 520)

        # Top bar: the donation link lives here so it is always one click away.
        topbar = ttk.Frame(root)
        topbar.pack(fill="x", padx=6, pady=(6, 0))
        ttk.Button(topbar, text="☕ Support this project", command=self._support).pack(side="right")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=6, pady=(6, 0))

        # Build every tab.
        self._build_profile()
        self._build_brokers()
        self._build_letters()
        self._build_requests()
        self._build_send()
        self._build_forms()
        self._build_reply()
        self._build_inbox()
        self._build_chase()
        self._build_status()
        self._build_auto()

        # Shared output log along the bottom.
        self.log = scrolledtext(self.root)
        self.log.pack(fill="both", expand=False, padx=6, pady=6)
        self._welcome()

    # ---------------------------------------------------------------- helpers
    def _support(self):
        try:
            webbrowser.open(DONATE_URL)
        except Exception:
            pass
        self._say("Thank you! If this tool saved you from spam, consider buying me a coffee: " + DONATE_URL)

    def _say(self, text):
        """Thread-safe append to the log."""
        def put():
            self.log.text.configure(state="normal")
            self.log.text.insert("end", text.rstrip() + "\n")
            self.log.text.see("end")
        self.root.after(0, put)

    def _run(self, fn):
        """Run fn on a worker thread; surface errors in the log, never crash the UI."""
        def worker():
            try:
                fn()
            except Exception as exc:  # noqa: BLE001 - show any problem to the user
                self._say("Error: " + str(exc))
        threading.Thread(target=worker, daemon=True).start()

    def _welcome(self):
        self._say(
            "Welcome. Set your profile, load the broker list, then write letters.\n"
            "Letters are drafts on this computer; you send them from your own free mailbox.\n"
            "Nothing leaves your machine except the letters you send and the mail you read.\n"
            "Enjoying it? Support the project: " + DONATE_URL
        )

    def _refresh_refs(self):
        """Rebuild the request dropdown used by the Replies tab."""
        if not hasattr(self, "reply_ref"):
            return
        values = ["(auto)"] + [
            f"{ref}  —  {self.state['brokers'].get(r['broker'], {}).get('name', r['broker'])}"
            for ref, r in self.state["requests"].items()
        ]
        self.reply_ref["values"] = values
        if not self.reply_ref.get():
            self.reply_ref.set("(auto)")

    def _broker_rows(self):
        rows = []
        for key, broker in sorted(self.state.get("brokers", {}).items(), key=lambda kv: kv[1]["name"].lower()):
            rows.append((broker.get("name", key), broker.get("email", "") or addresses.form_url(broker) or ""))
        return rows

    # ------------------------------------------------------------------- tabs
    def _build_profile(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="1. Profile")

        self.profile_vars = {}
        fields = [
            ("name", "Full legal name"),
            ("email", "Email (brokers reply here)"),
            ("email2", "Second email, comma separated (optional)"),
            ("city", "City / town (optional)"),
            ("region", "Region / state (optional)"),
            ("country", "Country (optional)"),
        ]
        for i, (key, label) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky="w", pady=3)
            var = tk.StringVar()
            ttk.Entry(frame, textvariable=var, width=46).grid(row=i, column=1, sticky="ew", pady=3)
            self.profile_vars[key] = var

        # Jurisdiction dropdown.
        row = len(fields)
        ttk.Label(frame, text="Where you live (laws the letter quotes)").grid(row=row, column=0, sticky="w")
        self.place_var = tk.StringVar(value="other")
        place_menu = ttk.Combobox(frame, textvariable=self.place_var, width=44, state="readonly",
                                  values=[label for _key, label in PLACE_OPTIONS])
        place_menu.grid(row=row, column=1, sticky="ew", pady=3)
        place_menu.bind("<<ComboboxSelected>>", self._on_place)

        row += 1
        ttk.Label(frame, text="Reply-only address (y/n): optional").grid(row=row, column=0, sticky="w")
        self.reply_only_var = tk.StringVar(value="n")
        ttk.Entry(frame, textvariable=self.reply_only_var, width=10).grid(row=row, column=1, sticky="w")

        row += 1
        ttk.Label(frame, text="Catch-all domain for per-broker addresses (optional)").grid(row=row, column=0, sticky="w")
        self.alias_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.alias_var, width=46).grid(row=row, column=1, sticky="ew")

        ttk.Button(frame, text="Save profile", command=self._save_profile).grid(row=row + 1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        frame.columnconfigure(1, weight=1)

    def _on_place(self, _event):
        # Keep a hidden mapping so the saved place key is correct.
        self._place_key = PLACE_BY_LABEL.get(self.place_var.get(), "other")

    def _save_profile(self):
        def action():
            key = getattr(self, "_place_key", None) or PLACE_BY_LABEL.get(self.place_var.get(), "other")
            person.set_profile(
                self.state,
                self.profile_vars["name"].get(),
                self.profile_vars["email"].get(),
                self.profile_vars["city"].get(),
                self.profile_vars["region"].get(),
                self.profile_vars["country"].get(),
                key,
                self.profile_vars["email2"].get(),
                self.reply_only_var.get().strip().lower() in ("y", "yes"),
                self.alias_var.get(),
            )
            rewritten = tracker.redraft(self.state)
            storage.save(self.state)
            self._say("Profile saved. " + (f"{len(rewritten)} unsent letter(s) rewritten with your new details." if rewritten else ""))
        self._run(action)

    def _build_brokers(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="2. Brokers")

        top = ttk.Frame(frame)
        top.pack(fill="x")
        ttk.Button(top, text="Load broker list", command=self._load_brokers).pack(side="left")
        ttk.Button(top, text="Add broker", command=self._add_broker).pack(side="left", padx=6)

        self.broker_search = ttk.Entry(frame)
        self.broker_search.pack(fill="x", pady=(8, 4))
        self.broker_search.bind("<KeyRelease>", lambda e: self._show_brokers())

        self.broker_view = tk.Text(frame, height=18, wrap="word")
        self.broker_view.pack(fill="both", expand=True, pady=4)

        ttk.Button(frame, text="Show current list", command=self._show_brokers).pack(anchor="w")

    def _load_brokers(self):
        def action():
            result = roster.load_brokers(self.state)
            storage.save(self.state)
            self._say(f"Loaded {result.get('in_registry', 0)} entries from {result.get('from', '?')}. "
                     f"New: {result.get('new', 0)}, with email: {result.get('with_email', 0)}, removed: {result.get('dropped', 0)}.")
            self._show_brokers()
            self._refresh_refs()
        self._run(action)

    def _add_broker(self):
        def action():
            dialog = tk.Toplevel(self.root)
            dialog.title("Add broker")
            dialog.transient(self.root)
            dialog.grab_set()
            ttk.Label(dialog, text="Company name").pack(padx=12, pady=(12, 0))
            name = ttk.Entry(dialog, width=40)
            name.pack(padx=12)
            ttk.Label(dialog, text="Email (optional)").pack(padx=12, pady=(8, 0))
            email = ttk.Entry(dialog, width=40)
            email.pack(padx=12)
            ttk.Label(dialog, text="Website / privacy page (optional)").pack(padx=12, pady=(8, 0))
            site = ttk.Entry(dialog, width=40)
            site.pack(padx=12, pady=(0, 12))

            def save():
                roster.add_broker(self.state, name.get().strip(), email.get().strip(), site.get().strip())
                storage.save(self.state)
                self._say("Added broker. It is now in your list; its letter waits on your send page.")
                self._show_brokers()
                dialog.destroy()
            ttk.Button(dialog, text="Save", command=save).pack(pady=10)
        self._run(action)

    def _show_brokers(self):
        want = self.broker_search.get().strip().lower()
        rows = [ (n, e) for n, e in self._broker_rows() if not want or want in n.lower() ]
        self.broker_view.delete("1.0", "end")
        if not rows:
            self.broker_view.insert("end", "No brokers yet. Click 'Load broker list'.")
            return
        for name, contact in rows:
            self.broker_view.insert("end", f"{name}    {contact}\n")

    def _build_letters(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="3. Letters")

        grid = ttk.Frame(frame)
        grid.pack(fill="x")
        ttk.Label(grid, text="Only names containing (optional)").grid(row=0, column=0, sticky="w")
        self.letter_match = ttk.Entry(grid, width=30)
        self.letter_match.grid(row=0, column=1, sticky="w", padx=6)
        ttk.Label(grid, text="How many letters").grid(row=1, column=0, sticky="w")
        self.letter_limit = ttk.Spinbox(grid, from_=1, to=200, width=8)
        self.letter_limit.set(20)
        self.letter_limit.grid(row=1, column=1, sticky="w", padx=6)
        self.letter_everything = tk.BooleanVar(value=False)
        ttk.Checkbutton(grid, text="Ask app platforms to close accounts too (only when a name is given above)",
                       variable=self.letter_everything).grid(row=2, column=0, columnspan=2, sticky="w")

        ttk.Button(frame, text="Write deletion letters", command=self._write_letters).pack(anchor="w", pady=(10, 0))

    def _write_letters(self):
        def action():
            match = self.letter_match.get().strip()
            limit = int(self.letter_limit.get())
            everything = bool(self.letter_everything.get()) and bool(match)
            made = tracker.prepare(self.state, limit, match, everything=everything)
            storage.save(self.state)
            if not made:
                self._say("No new letters to write. Everyone matching already asked, or no brokers loaded yet.")
                return
            self._say(f"Wrote {len(made)} letter(s). Drafts are in {storage.home() / 'outbox'}.")
            for request in made[:8]:
                broker = self.state["brokers"][request["broker"]]
                self._say(f"  {request['ref']}  {broker['name']}  <{broker.get('email', '')}>")
            if len(made) > 8:
                self._say(f"  ... and {len(made) - 8} more.")
            self._say("Open the send page to send them, or run Send below. Then 'Mark sent' so the clock starts.")
            self._refresh_refs()
        self._run(action)

    def _build_requests(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="4. My requests")

        ttk.Label(frame, text="Every letter you have prepared, with its reference, the broker and where it stands.").pack(anchor="w")

        columns = ("ref", "broker", "state", "sent", "due")
        self.requests_tree = ttk.Treeview(frame, columns=columns, show="headings", height=16)
        for col, text, width in (
            ("ref", "Reference", 130),
            ("broker", "Broker", 260),
            ("state", "State", 160),
            ("sent", "Sent", 110),
            ("due", "Reply due", 110),
        ):
            self.requests_tree.heading(col, text=text)
            self.requests_tree.column(col, width=width, anchor="w")
        self.requests_tree.pack(fill="both", expand=True, pady=6)

        controls = ttk.Frame(frame)
        controls.pack(fill="x")
        ttk.Button(controls, text="Refresh list", command=self._show_requests).pack(side="left")
        ttk.Button(controls, text="Forget selected", command=self._forget_selected).pack(side="left", padx=6)

    def _show_requests(self):
        self.requests_tree.delete(*self.requests_tree.get_children())
        for ref, request in self.state.get("requests", {}).items():
            broker = self.state["brokers"].get(request["broker"], {})
            sent = tracker.clock.day(request["sent_at"]) if request.get("sent_at") else "—"
            due = tracker.clock.day(request["due_at"]) if request.get("due_at") else "—"
            self.requests_tree.insert("", "end", iid=ref, values=(
                ref, broker.get("name", request["broker"]),
                tracker.STATE_WORDS.get(request["state"], request["state"]),
                sent, due,
            ))

    def _forget_selected(self):
        def action():
            selected = self.requests_tree.selection()
            if not selected:
                self._say("Select a request in the table first.")
                return
            for ref in selected:
                self.state["requests"].pop(ref, None)
            storage.save(self.state)
            self._show_requests()
            self._refresh_refs()
            self._say(f"Removed {len(selected)} request record(s) from your list.")
        self._run(action)

    def _build_send(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="5. Send")

        ttk.Label(frame, text="Send the drafts from your own free mailbox. No password needed for the send page.").pack(anchor="w")
        ttk.Button(frame, text="Open send page (in browser)", command=self._open_send_page).pack(anchor="w", pady=8)

        smtp = ttk.Frame(frame)
        smtp.pack(fill="x", pady=6)
        ttk.Label(smtp, text="SMTP host (optional)").grid(row=0, column=0, sticky="w")
        self.smtp_host = ttk.Entry(smtp, width=28)
        self.smtp_host.grid(row=0, column=1, sticky="w", padx=6)
        ttk.Label(smtp, text="App password (optional)").grid(row=1, column=0, sticky="w")
        self.smtp_pass = ttk.Entry(smtp, width=28, show="*")
        self.smtp_pass.grid(row=1, column=1, sticky="w", padx=6)
        ttk.Label(smtp, text="Port (optional)").grid(row=2, column=0, sticky="w")
        self.smtp_port = ttk.Entry(smtp, width=10)
        self.smtp_port.grid(row=2, column=1, sticky="w", padx=6)

        sendrow = ttk.Frame(frame)
        sendrow.pack(fill="x", pady=6)
        ttk.Label(sendrow, text="Send now (limit)").pack(side="left")
        self.send_limit = ttk.Spinbox(sendrow, from_=1, to=100, width=6)
        self.send_limit.set(20)
        self.send_limit.pack(side="left", padx=6)
        ttk.Button(sendrow, text="Send pending letters", command=self._send_now).pack(side="left")

        ttk.Button(frame, text="Mark all drafted letters as sent", command=self._mark_sent).pack(anchor="w", pady=6)

    def _open_send_page(self):
        def action():
            path = pages.write_send_page(self.state)
            self._say(f"Send page written: {path}")
            try:
                webbrowser.open("file://" + str(path))
            except Exception:
                pass
        self._run(action)

    def _send_now(self):
        def action():
            host = self.smtp_host.get().strip()
            if host:
                os.environ["FDB_SMTP_HOST"] = host
            port = self.smtp_port.get().strip()
            if port:
                os.environ["FDB_SMTP_PORT"] = port
            password = self.smtp_pass.get().strip()
            if password:
                os.environ["FDB_SMTP_PASS"] = password
            limit = int(self.send_limit.get())
            done = tracker.send_all(self.state, limit, password or None)
            storage.save(self.state)
            self._say("Sent: " + (", ".join(done) if done else "nothing waiting."))
        self._run(action)

    def _mark_sent(self):
        def action():
            done = tracker.record_sent(self.state, ["all"])
            storage.save(self.state)
            self._say("Marked as sent: " + (", ".join(done) if done else "nothing.") + " The clock is running.")
        self._run(action)

    def _build_forms(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="6. Forms")
        ttk.Label(frame, text="For brokers that publish no email and insist on a web form.\n"
                              "Prepare the form text, then open the forms page and paste it yourself.").pack(anchor="w")
        ttk.Button(frame, text="Prepare forms", command=self._prepare_forms).pack(anchor="w", pady=8)
        ttk.Button(frame, text="Open forms page (in browser)", command=self._open_forms_page).pack(anchor="w")

    def _prepare_forms(self):
        def action():
            made = tracker.prepare_forms(self.state, 10, "")
            storage.save(self.state)
            self._say(f"Prepared {len(made)} form sheet(s). Open the forms page to fill them in.")
        self._run(action)

    def _open_forms_page(self):
        def action():
            path = pages.write_forms_page(self.state)
            self._say(f"Forms page written: {path}")
            try:
                webbrowser.open("file://" + str(path))
            except Exception:
                pass
        self._run(action)

    def _build_reply(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="7. Reply")

        ttk.Label(frame, text="Paste the broker's reply. It tells you what they meant and writes your answer.").pack(anchor="w")
        sel = ttk.Frame(frame)
        sel.pack(fill="x", pady=4)
        ttk.Label(sel, text="Which request").pack(side="left")
        self.reply_ref = ttk.Combobox(sel, width=40, state="readonly")
        self.reply_ref.pack(side="left", padx=6)
        self._refresh_refs()

        self.reply_text = tk.Text(frame, height=10, wrap="word")
        self.reply_text.pack(fill="both", expand=True, pady=4)
        ttk.Button(frame, text="Read reply", command=self._read_reply).pack(anchor="w", pady=6)

    def _read_reply(self):
        def action():
            text = self.reply_text.get("1.0", "end").strip()
            chosen = self.reply_ref.get()
            ref = "" if chosen == "(auto)" else chosen.split("  ")[0]
            result = replies.read_reply(self.state, ref, text)
            storage.save(self.state)
            self._say(f"{result['broker']}: {result['meaning']}")
            answer = result.get("answer")
            if answer and answer.get("body"):
                self._say("Your answer is written. Reply to their email with this text:")
                self._say(answer["body"])
            self._refresh_refs()
        self._run(action)

    def _build_inbox(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="8. Inbox")
        ttk.Label(frame, text="Read broker replies straight from your mailbox. It only looks; it changes nothing there.").pack(anchor="w")
        self.inbox_pass = ttk.Entry(frame, width=40, show="*")
        self.inbox_pass.pack(anchor="w", pady=6)
        ttk.Label(frame, text="App password for your mailbox (not saved).").pack(anchor="w")
        ttk.Button(frame, text="Read mailbox", command=self._read_inbox).pack(anchor="w", pady=8)

    def _read_inbox(self):
        def action():
            password = self.inbox_pass.get().strip() or None
            if password:
                os.environ["FDB_SMTP_PASS"] = password
            missing = []
            found = inbound.inbox(self.state, password, missing=missing)
            storage.save(self.state)
            if not found:
                self._say("No new replies.")
            for item in found:
                self._say(f"{item['broker']}: {item['meaning']}")
                answer = item.get("answer")
                if answer and answer.get("to"):
                    self._say("Answer written. It is on your send page.")
            if missing:
                self._say(inbound.MISSING_FOLDERS + ", ".join(missing))
        self._run(action)

    def _build_chase(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="9. Chase")
        ttk.Label(frame, text="Reminders for brokers that went quiet, and where to complain about the rest.").pack(anchor="w")
        ttk.Button(frame, text="Chase the quiet ones", command=self._chase).pack(anchor="w", pady=8)

    def _chase(self):
        def action():
            out = tracker.chase(self.state)
            storage.save(self.state)
            if not out["reminders"] and not out["complaints"]:
                self._say("Nobody to chase today. Come back when they are late.")
            for item in out["reminders"]:
                where = "forms page" if item.get("form") else "send page"
                self._say(f"Reminder for {item['broker']} written for the {where}.")
            for item in out["complaints"]:
                self._say(f"{item['broker']}: {item['why']}. Complain to {item['regulator']}. {item['how']}")
        self._run(action)

    def _build_status(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="10. Status")
        ttk.Button(frame, text="Show status", command=self._status).pack(anchor="w", pady=8)

    def _status(self):
        def action():
            info = tracker.status(self.state)
            self._say(f"You: {info['you'] or '(not set)'}")
            self._say(f"Brokers known: {info['brokers_known']} (with email: {info['brokers_with_email']})")
            self._say(f"Requests: {info['requests']}")
            for state_word, count in info["by_state"].items():
                self._say(f"  {state_word}: {count}")
            self._say(f"Overdue: {info['overdue']}")
            self._say(f"Work-contact sellers: {info['work_contact_sellers']}")
            self._say(f"App platforms: {info['app_platforms']}")
            self._say(info["note"])
        self._run(action)

    def _build_auto(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="11. Auto")
        ttk.Label(frame, text="The whole routine in one go: refresh the list, write letters, chase, and optionally send/read mail.").pack(anchor="w")
        grid = ttk.Frame(frame)
        grid.pack(fill="x", pady=6)
        ttk.Label(grid, text="Letters per run").grid(row=0, column=0, sticky="w")
        self.auto_limit = ttk.Spinbox(grid, from_=1, to=100, width=8)
        self.auto_limit.set(20)
        self.auto_limit.grid(row=0, column=1, sticky="w", padx=6)
        self.auto_send = tk.BooleanVar(value=False)
        ttk.Checkbutton(grid, text="Also send (uses the app password above)", variable=self.auto_send).grid(row=1, column=0, columnspan=2, sticky="w")
        self.auto_inbox = tk.BooleanVar(value=False)
        ttk.Checkbutton(grid, text="Also read replies from your mailbox", variable=self.auto_inbox).grid(row=2, column=0, columnspan=2, sticky="w")
        ttk.Button(frame, text="Run auto routine", command=self._auto).pack(anchor="w", pady=8)

    def _auto(self):
        def action():
            limit = int(self.auto_limit.get())
            send = bool(self.auto_send.get())
            read = bool(self.auto_inbox.get())
            password = self.inbox_pass.get().strip()
            if send and password:
                os.environ["FDB_SMTP_PASS"] = password
            done = tracker.routine(self.state, limit, send, read)
            storage.save(self.state)
            self._say(f"Auto routine done. New brokers: {done['new_brokers']}, letters written: {done['letters_written']}, "
                     f"forms waiting: {done['forms_waiting']}, reminders: {done['reminders_written']}, complaints ready: {done['complaints_ready']}.")
            if done.get("sent"):
                self._say("Sent: " + ", ".join(done["sent"]))
            for note in done.get("notes", []):
                self._say(note)
            self._show_brokers()
            self._show_requests()
            self._refresh_refs()
        self._run(action)


class scrolledtext(tk.Frame):
    """A read-mostly log pane with a scrollbar."""

    def __init__(self, master):
        super().__init__(master)
        self.text = tk.Text(self, height=10, wrap="word", state="disabled", bg="#111", fg="#eee")
        scroll = ttk.Scrollbar(self, command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        self.text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()