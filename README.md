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

## Where it works

The tool knows which law applies where; the letter it drafts quotes that law.

| Place | Law behind it |
|---|---|
| California | California Consumer Privacy Act deletion and opt-out request |

| Colorado | Colorado Privacy Act deletion and opt-out request (C.R.S. 6-1-1306) |

| Connecticut | Connecticut Data Privacy Act deletion and opt-out request (Conn. Gen. Stat. section 42-518) |

| Delaware | Delaware Personal Data Privacy Act deletion and opt-out request (6 Del. C. section 12D-104) |

| Indiana | Indiana Consumer Data Protection deletion and opt-out request (Ind. Code 24-15-3-1) |

| Iowa | Iowa Code chapter 715D deletion and opt-out request (Iowa Code section 715D.3) |

| Kentucky | Kentucky consumer data protection deletion and opt-out request (KRS 367.3615) |

| Maryland | Maryland Online Data Privacy Act deletion and opt-out request (Md. Code, Commercial Law section 14-4705) |

| Minnesota | Minnesota Consumer Data Privacy Act deletion and opt-out request (Minnesota Statutes, section 325M.14) |

| Montana | Montana Consumer Data Privacy Act deletion and opt-out request (MCA 30-14-2808) |

| Nebraska | Nebraska Data Privacy Act deletion and opt-out request (Neb. Rev. Stat. section 87-1107) |

| New Hampshire | New Hampshire RSA 507-H deletion and opt-out request (RSA 507-H:4) |

| New Jersey | New Jersey Data Privacy Act deletion and opt-out request (N.J.S.A. 56:8-166.10) |

| Oregon | Oregon Consumer Privacy Act deletion and opt-out request (ORS 646A.574) |

| Rhode Island | Rhode Island Data Transparency and Privacy Protection Act deletion and opt-out request (R.I. Gen. Laws section 6-48.1-5(e)) |

| Tennessee | Tennessee Information Protection Act deletion and opt-out request (Tenn. Code Ann. 47-18-3304) |

| Texas | Texas Business and Commerce Code chapter 541 deletion and opt-out request (section 541.051) |

| Utah | Utah Consumer Privacy Act deletion and opt-out request (Utah Code section 13-61-201) |

| Virginia | Virginia Consumer Data Protection Act deletion and opt-out request (Code of Virginia section 59.1-577) |

| Another US state | State privacy law deletion and opt-out request |

| Quebec | Quebec Law 25 cessation of dissemination request |

| Canada, outside Quebec | PIPEDA withdrawal of consent and deletion request |

| European Union, Norway, Iceland or Liechtenstein | GDPR Article 17 erasure and Article 21 objection |

| United Kingdom | UK GDPR Article 17 erasure and Article 21 objection |

| Brazil | LGPD Article 18 elimination and objection request |

| Australia | Privacy Act 1988 direct marketing opt-out and destruction request |

| New Zealand | Privacy Act 2020 access request and request to stop disclosing and destroy |

| Switzerland | Swiss FADP objection, deletion and access request |

| Mexico | LFPDPPP Article 24 cancellation request and withdrawal of consent |

| South Africa | POPIA section 11 objection and section 24 deletion request |

| Japan | APPI request to stop third-party provision and delete (Articles 27 and 35) |

| Chile | Chile Law 19.628 Article 12 elimination and blocking request |

| Argentina | Argentina Law 25,326 withdrawal from advertising databases and suppression request |

| Colombia | Colombia Law 1581 claim to revoke authorization and suppress data |

| Ecuador | Ecuador LOPDP objection to direct marketing and deletion request |

| Peru | Peru Law 29733 refusal of advertising use and suppression request |

| Uruguay | Uruguay Law 18,331 withdrawal from advertising databases and suppression request |

| Israel | Israel Protection of Privacy Law section 17F deletion demand |

| India | Personal data deletion request (India) |

| Türkiye | KVKK 11. madde kapsamında silme başvurusu (Türkiye Law No. 6698, Article 11 erasure request) |

| South Korea | South Korea PIPA Article 37 request to stop processing |

| Singapore | Singapore PDPA withdrawal of consent and deletion request |

| Hong Kong | Hong Kong direct marketing opt-out under sections 35G and 35L |

| Taiwan | Taiwan PDPA objection to marketing and deletion request |

| Albania | Albania direct marketing objection and erasure request |

| Bosnia and Herzegovina | Bosnia and Herzegovina objection to direct marketing |

| Kosovo | Kosovo objection to direct marketing and erasure request |

| Montenegro | Montenegro objection to direct marketing and deletion request |

| North Macedonia | North Macedonia withdrawal of direct marketing consent |

| Serbia | Serbia objection to direct advertising and erasure request |

| Ukraine | Ukraine objection to processing of personal data |

| Moldova | Moldova direct marketing objection and erasure request |

| Costa Rica | Costa Rica personal data access and deletion request |

| El Salvador | El Salvador objection and cancellation request |

| Nicaragua | Nicaragua removal from advertising lists |

| Panama | Panama access, cancellation and objection request |

| Dominican Republic | Dominican Republic removal from advertising databases |

| Jamaica | Jamaica direct marketing objection |

| Barbados | Barbados written notice to stop direct marketing |

| The Bahamas | Bahamas request to stop using data for direct marketing |

| Belize | Deletion request under your privacy policy |

| Guatemala | Deletion request under your privacy policy |

| Honduras | Deletion request under your privacy policy |

| Trinidad and Tobago | Deletion request under your privacy policy |

| Guyana | Deletion request under your privacy policy |

| Suriname | Deletion request under your privacy policy |

| Anywhere else | Deletion request under your privacy policy |

## Where your data lives

In one file, `state.json`, in `.fuck_data_brokers` in your home folder (or `FDB_HOME`). Nothing is uploaded anywhere.

## Support

Enjoying it? Buy me a coffee: https://www.buymeacoffee.com/aurorauap

## License

MIT. Based on gary23w/f-ck_data_brokers (the broker list is a public record published by the State of California and is not covered by this license).