import os
import csv
import argparse
import genanki
import sys

# --- Configuration ---
INPUT_FOLDER = 'csv_files'
# ---------------------

def create_apkg(filename):
    # 1. Path Handling
    if not filename.endswith('.csv'):
        filename += '.csv'

    input_path = os.path.join(INPUT_FOLDER, filename)
    deck_name = os.path.splitext(filename)[0]
    output_file = f"{deck_name}.apkg"

    if not os.path.exists(input_path):
        print(f"Error: File not found at {input_path}")
        sys.exit(1)

    # 2. Define Anki Model (Simple Front/Back)
    # Using fixed IDs based on name hashing would be better for updates, 
    # but random is sufficient for one-off generation.
    model_id = 1607392319  
    my_model = genanki.Model(
        model_id,
        'Simple Model',
        fields=[
            {'name': 'Question'},
            {'name': 'Answer'},
        ],
        templates=[
            {
                'name': 'Card 1',
                'qfmt': '{{Question}}',
                'afmt': '{{FrontSide}}<hr id="answer">{{Answer}}',
            },
        ])

    # 3. Define Deck
    # Generate a semi-unique ID based on the deck name hash to avoid collisions
    deck_id = abs(hash(deck_name)) % (10 ** 10)
    my_deck = genanki.Deck(deck_id, deck_name)

    # 4. Read CSV and Fill Deck
    print(f"Reading from: {input_path}")
    try:
        with open(input_path, encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile, delimiter=';') # Expecting semicolon from previous steps
            count = 0
            for row in reader:
                if len(row) >= 2:
                    # Create Note
                    note = genanki.Note(
                        model=my_model,
                        fields=[row[0], row[1]]
                    )
                    my_deck.add_note(note)
                    count += 1
                else:
                    print(f"Skipping malformed row: {row}")

        # 5. Export
        genanki.Package(my_deck).write_to_file(output_file)
        print(f"Success! Created '{output_file}' with {count} cards.")

    except Exception as e:
        print(f"Error processing file: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Convert CSV to Anki .apkg')
    parser.add_argument('filename', help='The CSV file name (inside csv_files folder)')
    
    args = parser.parse_args()
    create_apkg(args.filename)