# Fuck Data Brokers — GUI

A desktop GUI (Windows / Linux / macOS) for the free [fuck_data_brokers](https://github.com/gary23w/f-ck_data_brokers) tool: write proper legal deletion and opt-out letters to data brokers, send them from your own free mailbox, read their replies, and chase the quiet ones — all from your own computer.

Built on the MIT-licensed `fuck_data_brokers` package; this repository adds the GUI wrapper and pre-built executables.

## What it does

- Writes deletion/opt-out letters in your name, quoting the law where you live.
- Keeps every letter as a draft on your computer; you send them from your own mailbox.
- Reads broker replies and tells you what each excuse means and what to answer.
- Tracks each request from draft to done and chases the quiet ones.

## Run it

### From source (any OS with Python 3.8+)

    python gui_app.py          # Linux/macOS: python3 gui_app.py, or ./run-gui.sh
    run-gui.bat                # Windows

### Pre-built executables

Every push runs the "Build GUI executables" workflow:

- Open the Actions tab of this repo, download the artifact for your OS, unzip it, and run it.
- Or push a tag starting with `v` to get a GitHub Release with the executables attached.

## Tabs

1. **Profile** — whose details the brokers remove.
2. **Brokers** — load the public broker list; add your own.
3. **Letters** — write deletion letters as drafts.
4. **My requests** — every letter you prepared, with its reference and state.
5. **Send** — open the send page, or send through your own mailbox.
6. **Forms** — brokers that insist on a web form.
7. **Reply** — paste a broker's reply, get the meaning and your answer.
8. **Inbox** — read replies straight from your mailbox.
9. **Chase** — reminders and regulator complaints.
10. **Status** — where everything stands.
11. **Auto** — the whole routine in one go.

## Where your data lives

In one file, `state.json`, in `.fuck_data_brokers` in your home folder (or `FDB_HOME`). Nothing is uploaded anywhere.

## Support

Enjoying it? Buy me a coffee: https://www.buymeacoffee.com/aurorauap

## License

MIT. Based on gary23w/f-ck_data_brokers (the broker list is a public record published by the State of California and is not covered by this license).