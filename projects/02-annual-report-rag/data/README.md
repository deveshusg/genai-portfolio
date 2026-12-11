# Data

The pipeline runs on the **AWL Agri Business Limited (formerly Adani Wilmar Limited) Annual Report FY2024-25**,
a 485-page, 22 MB public filing. It is not committed to this repository.

## Get the PDF

1. Download the FY2024-25 annual report from the company's investor relations page
   ([awl.in](https://www.awl.in)) or from its exchange filings (NSE symbol `AWL`, BSE scrip code `543458`,
   filed with the AGM notice on 3 June 2025).
2. Save it here as `awl_annual_report_fy2024_25.pdf`, or let the helper do it:

```powershell
python download_data.py --url "<direct link to the PDF>"
python download_data.py --from "C:\path\to\AWL Limited Annual Report for FY2024-25.pdf"
```

The helper checks the file's SHA-256 against the copy used for the results in the project README.
