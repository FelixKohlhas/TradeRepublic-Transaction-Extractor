# Trade Republic Transaction Extractor

A LLM-based tool that converts PDF transaction exports from Trade Republic to machine-readable CSV format for further analysis and processing.

## Overview

Trade Republic only provides transaction history as PDF exports, which are difficult to process programmatically. This tool uses OpenAI's GPT models to parse and extract transaction data from these PDFs, converting them into structured CSV files that can be imported into spreadsheets, databases, or financial analysis tools.

> This tool is not affiliated with Trade Republic. Always verify the extracted data against your original PDF files before making financial decisions based on the output.

## Features

- 🤖 **AI-Powered Extraction**: Uses OpenAI's GPT models for PDF parsing
- 📄 **Batch Processing**: Process single files or entire directories of PDF exports
- 🔧 **Flexible Configuration**: Environment-based API key management and customizable settings  
- 📊 **Structured Output**: Clean CSV format with standardized transaction types and dates
- 🚀 **Easy to Use**: Simple command-line interface with multiple processing options
- 📝 **Detailed Logging**: Optional verbose mode for monitoring processing steps

## Transaction Types Supported

The tool categorizes transactions into the following standardized types:
- `bank_transfer` - Money transfers to/from bank accounts
- `card_transaction` - Debit/credit card payments
- `stock_trade` - Stock purchases and sales
- `interest` - Interest payments and charges
- `other` - Any other transaction types

## CSV Output Format

The generated CSV files contain the following columns:
- `date` - Transaction date in YYYY-MM-DD format
- `cumul_amount` - Cumulative account balance after transaction (EUR)
- `amount` - Transaction amount (positive for credits, negative for debits)
- `type` - Standardized transaction type
- `description` - Original transaction description

## Prerequisites

- Python 3.7 or higher
- `pdftotext` utility (part of poppler-utils)
- OpenAI API key

### Installing pdftotext

**macOS (using Homebrew):**
```bash
brew install poppler
```

**Ubuntu/Debian:**
```bash
sudo apt-get install poppler-utils
```

**Windows:**
Download poppler for Windows from [https://github.com/oschwartz10612/poppler-windows/releases](https://github.com/oschwartz10612/poppler-windows/releases) and add it to your PATH.

## Installation

1. Clone or download this repository:
```bash
git clone https://github.com/FelixKohlhas/TradeRepublic-Transaction-Extractor.git
cd TradeRepublic-Transaction-Extractor
```

2. Install Python dependencies:
```bash
pip install openai python-dotenv jinja2
```

3. Set up your OpenAI API key:
   - Copy your API key from [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
   - Edit the `.env` file and replace `your_openai_api_key_here` with your actual API key:
```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
```

## Usage

### Directory Structure

Ensure your project has the following structure:
```
TradeRepublic-Transaction-Extractor/
├── pdf_to_csv.py          # Main script
├── pdf_to_csv_prompt.j2   # AI prompt template
├── .env                   # Environment variables (API key)
├── input/                 # Place your PDF files here
│   ├── 2024_07.pdf
│   ├── 2024_08.pdf
│   └── ...
├── output/                # Output folder
│   ├── txt/               # Temporary text files (auto-created)
│   └── csv/               # CSV files will be generated here
```

### Basic Usage

**Process all PDF files in the input directory:**
```bash
python pdf_to_csv.py --all
```

**Process a specific file:**
```bash
python pdf_to_csv.py --file 2024_07.pdf
```

**Process multiple specific files:**
```bash
python pdf_to_csv.py --file 2024_07.pdf 2024_08.pdf 2024_09.pdf
```

**Process files with verbose output:**
```bash
python pdf_to_csv.py --all --verbose
```

**Skip already processed files (default):**
By default, the script will only process PDF files that do not have a corresponding CSV file in the output directory.

**Reprocess all files (overwrite existing CSVs):**
Add the `--reprocess` flag to force reprocessing and overwrite existing CSV files:
```bash
python pdf_to_csv.py --all --reprocess
```

### Advanced Usage

**Use a custom input directory:**
```bash
python pdf_to_csv.py --input-dir /path/to/your/pdfs --all
```

**Specify custom output directory:**
```bash
python pdf_to_csv.py --all --output-dir /path/to/output
```

**Use a different OpenAI model:**
```bash
python pdf_to_csv.py --all --model gpt-5
```

### Command Line Options

```
usage: pdf_to_csv.py [-h] (--file FILE [FILE ...] | --all) [--input-dir INPUT_DIR]
                     [--output-dir OUTPUT_DIR] [--model MODEL] [--verbose]

Convert Trade Republic PDF transaction exports to CSV format using LLM processing.

options:
  -h, --help            show this help message and exit
  --file FILE [FILE ...], -f FILE [FILE ...]
                        Specific PDF file(s) to process (without .pdf extension or full filename)
  --all, -a             Process all PDF files in the input directory
  --input-dir INPUT_DIR, -i INPUT_DIR
                        Directory containing PDF files (default: input)
  --output-dir OUTPUT_DIR, -o OUTPUT_DIR
                        Base output directory (default: output)
  --model MODEL, -m MODEL
                        OpenAI model to use (default: gpt-4o-mini)
  --verbose, -v         Enable verbose output
  --reprocess           Reprocess files even if CSV already exists (default: only process files without CSV)

Examples:
  pdf_to_csv.py --file 2024_07.pdf              # Process single file
  pdf_to_csv.py --all                           # Process all PDFs in input/ directory
  pdf_to_csv.py --file 2024_07.pdf 2024_08.pdf # Process multiple specific files
  pdf_to_csv.py --input-dir /path/to/pdfs --all # Process all PDFs from custom directory
```

## Configuration

### Environment Variables

Create or edit the `.env` file in the project root:

```env
# OpenAI API Configuration (Required)
OPENAI_API_KEY=your_openai_api_key_here

# Model Configuration (Optional)
OPENAI_MODEL=gpt-4o-mini
```

### Supported Models

The tool works with the following OpenAI models:
- `gpt-5-mini` (default, good balance of cost vs performance)
- `gpt-5` (highest accuracy, most expensive)
- `gpt-5-nano` (lowest cost, fastest, least accurate)

| Model       | Input   | Cached input | Output   |
|-------------|---------|--------------|----------|
| gpt-5       | $1.25   | $0.125       | $10.00   |
| gpt-5-mini  | $0.25   | $0.025       | $2.00    |
| gpt-5-nano  | $0.05   | $0.005       | $0.40    |

`gpt-5-mini` is the default and recommended for most users.

## Example Workflow

1. **Export PDFs from Trade Republic**: Download your transaction history as PDF files
2. **Place PDFs**: Put all PDF files in the `input/` directory
3. **Run extraction**: Execute `python pdf_to_csv.py --all --verbose`
4. **Review results**: Check the generated CSV files in the `output/` directory
5. **Import data**: Use the CSV files in Excel, Google Sheets, or your analysis tool of choice

## Output Example

A typical CSV output looks like this:
```csv
date,cumul_amount,amount,type,description
2024-07-01,1000.00,1000.00,bank_transfer,"Überweisung von Girokonto"
2024-07-02,950.00,-50.00,stock_trade,"Kauf 2 Aktien Apple Inc."
2024-07-03,975.00,25.00,interest,"Zinsgutschrift"
2024-07-05,925.00,-50.00,card_transaction,"Kartenzahlung Supermarkt"
```

## Troubleshooting

### Common Issues

**"OPENAI_API_KEY not found"**
- Ensure your `.env` file exists and contains your API key
- Check that there are no extra spaces around the API key

**"pdftotext command not found"**
- Install poppler-utils as described in the Prerequisites section
- On Windows, ensure poppler is added to your PATH

**"No PDF files found"**
- Verify PDF files are in the correct directory (default: `input/`)
- Check file permissions and naming conventions

**"Failed to create text file"**
- Ensure you have write permissions in the project directory
- Check if the PDF file is corrupted or password-protected

### Getting Help

If you encounter issues:
1. Run with `--verbose` flag to see detailed processing steps
2. Check that your PDF files are standard Trade Republic exports
3. Verify your OpenAI API key has sufficient credits
4. Ensure all dependencies are properly installed

## Cost Considerations

Processing costs depend on the OpenAI model used and the size of your PDF files:
- `gpt-5-mini`: ~$0.01-0.05 per PDF file
- `gpt-5`: ~$0.05-0.20 per PDF file
- `gpt-5-nano`: ~$0.005-0.02 per PDF file

Typical Trade Republic monthly statements cost less than $0.02 each with `gpt-5-mini`.

## Contributing

Contributions are welcome! Please feel free to:
- Report bugs or issues
- Suggest new features
- Submit pull requests
- Improve documentation

## License

This project is provided as-is for personal use. Please ensure compliance with Trade Republic's terms of service when using their exported data.

## Disclaimer

This tool is not affiliated with Trade Republic. Always verify the extracted data against your original PDF files before making financial decisions based on the output.