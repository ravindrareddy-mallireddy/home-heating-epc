# Getting the EPC data

The EPC bulk download needs a GOV.UK One Login sign-in, so I did it by hand. The file I downloaded was `domestic-csv.zip` (about 8.34 GB, 7.8 GB on disk).

1. Go to https://get-energy-performance-data.communities.gov.uk/ and choose **Download files** (the service is in beta, so wording may change).
2. Sign in with GOV.UK One Login and accept the licence terms.
3. Download the **domestic** certificate data (CSV). It covers England and Wales, so the file is large. If the service lets you filter by local authority, these are the authorities that postcodes.io lists for NG districts: Amber Valley, Ashfield, Bassetlaw, Bolsover, Broxtowe, Erewash, Gedling, Mansfield, Melton, Newark and Sherwood, North Kesteven, North West Leicestershire, Nottingham, Rushcliffe, South Kesteven, West Lindsey. Otherwise download the whole file; the cleaner keeps only NG postcodes.
4. Put the downloaded `.csv` or `.zip` files in `data/raw/` (this folder is git-ignored on purpose).
5. Run `python3 scripts/02_clean_epc.py`, then `python3 scripts/02b_tidy_fact.py`, then `python3 scripts/03_summarise.py`.

The data dictionary (column definitions) is public: https://get-energy-performance-data.communities.gov.uk/download/data-dictionary?property_type=domestic

The real files use lowercase column names, so the cleaner upper-cases the headers before checking them. If columns are ever missing, the cleaner skips that file and prints which ones. The zip holds one `certificates-YYYY.csv` per year plus `recommendations-*.csv` files; the cleaner skips the recommendations files.

I used the bulk download rather than the developer API because the API also needs a sign-in and is not suited to pulling millions of rows.
