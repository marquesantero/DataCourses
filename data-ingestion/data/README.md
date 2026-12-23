# Synthetic data and delivery contract

Keep these files in their original directories. The [manifest](manifest.json) records each file’s size and SHA-256 digest. From the course directory, run `python3 tools/check_data.py` to verify them before upload.

- **input/** contains the main order batches. Expect malformed JSON, missing keys, invalid amounts, retries, deletes, and two different record images for the same version. Upload every part of a batch before starting its job.
- **formats/** contains CSV, TSV, compressed CSV, multiline JSON, XML, text, Parquet, ORC, and Avro samples. The COPY INTO lab uses only `formats/csv/`. The `csv_br` examples deliberately use decimal commas.
- **pipeline/** contains a separate event sequence for Lakeflow. The producer guarantees one record image per key and sequence. The fourth file includes a negative amount to test the expectation.
- **incidents/** contains a file that deliberately changes a previously delivered batch. Use a copy in an isolated schema and volume.

In production, publish the delivery manifest only after all files are available. The lab’s local manifest verifies the examples on disk.
