#!/usr/bin/env python3
"""
LLM-based Trade Republic Transaction Extractor

This tool converts PDF transaction exports from Trade Republic to CSV format
using OpenAI's GPT models to parse and structure the transaction data.
"""
import sys
import os
import argparse
import glob
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()

def get_pdf_files(input_dir):
    """Get list of PDF files in the input directory."""
    return sorted(glob.glob(os.path.join(input_dir, "*.pdf")))

def setup_directories():
    """Ensure required directories exist."""
    os.makedirs("output/txt", exist_ok=True)
    os.makedirs("output/csv", exist_ok=True)

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Convert Trade Republic PDF transaction exports to CSV format using LLM processing.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --file 2024_07.pdf              # Process single file
  %(prog)s --all                           # Process all PDFs in input/ directory
  %(prog)s --file 2024_07.pdf 2024_08.pdf # Process multiple specific files
  %(prog)s --input-dir /path/to/pdfs --all # Process all PDFs from custom directory
        """
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--file", "-f",
        nargs="+",
        help="Specific PDF file(s) to process (without .pdf extension or full filename)"
    )
    group.add_argument(
        "--all", "-a",
        action="store_true",
        help="Process all PDF files in the input directory"
    )
    
    parser.add_argument(
        "--input-dir", "-i",
        default="input",
        help="Directory containing PDF files (default: input)"
    )
    
    parser.add_argument(
        "--output-dir", "-o",
        default="output",
        help="Base output directory (default: output)"
    )

    parser.add_argument(
        "--reprocess",
        action="store_true",
        help="Reprocess files even if CSV already exists (default: only process files without CSV)"
    )

    parser.add_argument(
        "--model", "-m",
        default=os.getenv("OPENAI_MODEL", "gpt-5-mini"),
        help="OpenAI model to use (default: gpt-5-mini)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    return parser.parse_args()

def main():
    """Main function to process PDF files."""
    args = parse_arguments()

    # Set output directories to output/txt and output/csv (or custom base output dir)
    args.txt_dir = os.path.join(args.output_dir, "txt")
    args.csv_dir = os.path.join(args.output_dir, "csv")

    # Setup directories
    os.makedirs(args.txt_dir, exist_ok=True)
    os.makedirs(args.csv_dir, exist_ok=True)

    # Initialize OpenAI client
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY not found in environment variables.")
        print("Please set it in your .env file or as an environment variable.")
        sys.exit(1)

    client = OpenAI(api_key=api_key)

    # Determine files to process
    files_to_process = []

    if args.all:
        # Process all PDF files in input directory
        pdf_files = get_pdf_files(args.input_dir)
        files_to_process = [Path(f).stem for f in pdf_files]
        if args.verbose:
            print(f"Found {len(files_to_process)} PDF files in {args.input_dir}/")
    else:
        # Process specific files
        for file_arg in args.file:
            # Handle both with and without .pdf extension
            if file_arg.endswith('.pdf'):
                dataset = file_arg[:-4]
            else:
                dataset = file_arg

            # Check if file exists
            pdf_path = os.path.join(args.input_dir, f"{dataset}.pdf")
            if os.path.exists(pdf_path):
                files_to_process.append(dataset)
            else:
                print(f"Warning: File {pdf_path} not found, skipping...")

    if not files_to_process:
        print("No PDF files found to process.")
        sys.exit(1)

    # Process each file
    for dataset in files_to_process:
        csv_path = os.path.join(args.csv_dir, f"{dataset}.csv")
        if not args.reprocess and os.path.exists(csv_path):
            if args.verbose:
                print(f"Skipping {dataset}.pdf: CSV already exists at {csv_path}")
            continue
        process_pdf(dataset, client, args)

def process_pdf(dataset, client, args):
    """Process a single PDF file."""
    if args.verbose:
        print(f"Processing {dataset}.pdf...")

    pdf_path = os.path.join(args.input_dir, f"{dataset}.pdf")
    txt_path = os.path.join(args.txt_dir, f"{dataset}.txt")
    csv_path = os.path.join(args.csv_dir, f"{dataset}.csv")

    # Convert PDF to text using pdftotext
    if args.verbose:
        print(f"  Converting PDF to text...")
    os.system(f"pdftotext -layout '{pdf_path}' '{txt_path}'")

    if not os.path.exists(txt_path):
        print(f"Error: Failed to create text file for {dataset}.pdf")
        return

    # Load and render prompt template
    if args.verbose:
        print(f"  Loading prompt template...")

    from jinja2 import Environment, FileSystemLoader
    env = Environment(loader=FileSystemLoader("."))
    template = env.get_template("pdf_to_csv_prompt.j2")
    prompt = template.render()

    # Read the text file
    if args.verbose:
        print(f"  Reading extracted text...")

    try:
        with open(txt_path, "r", encoding="utf-8") as file:
            data = file.read()
    except Exception as e:
        print(f"Error reading text file {txt_path}: {e}")
        return

    # Prepare messages for OpenAI API
    messages = [
        {
            "role": "system",
            "content": prompt
        },
        {
            "role": "user",
            "content": data
        }
    ]

    # Call OpenAI API
    if args.verbose:
        print(f"  Processing with {args.model}...")

    try:
        chat_completion = client.chat.completions.create(
            messages=messages,
            model=args.model,
        )

        # Write CSV output
        if args.verbose:
            print(f"  Writing CSV to {csv_path}...")

        with open(csv_path, "w", encoding="utf-8") as file:
            file.write(chat_completion.choices[0].message.content)

        print(f"Successfully processed {dataset}.pdf -> {csv_path}")

    except Exception as e:
        print(f"Error processing {dataset}.pdf: {e}")

if __name__ == "__main__":
    main()