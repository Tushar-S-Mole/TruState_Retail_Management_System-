import csv

input_file = "C:/Users/asus/Desktop/TRUE/retail-backend/data/transactions.csv"   # path to your full CSV
output_file = "C:/Users/asus/Desktop/TRUE/retail-backend/data/transactions_500k.csv"


MAX_ROWS = 500000  # keep first 500k rows

count = 0

with open(input_file, "r", encoding="utf-8") as src, \
     open(output_file, "w", newline="", encoding="utf-8") as dest:

    reader = csv.reader(src)
    writer = csv.writer(dest)

    # Write header
    header = next(reader)
    writer.writerow(header)

    # Write first 500k rows
    for row in reader:
        if count >= MAX_ROWS:
            break
        writer.writerow(row)
        count += 1

print("DONE! Created 500k-row file:", output_file)
