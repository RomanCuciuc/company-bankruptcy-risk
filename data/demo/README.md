# Demonstration profiles
Roman owns this input. Copy the header-only companies.template.csv to companies.csv after the real profiles have been selected.

Use five fictional names with all 50 financial values in registry units taken together from each complete real held-out observation. Preserve source_row_id and known outcome metadata. Select cases after the model and final evaluation are frozen. Do not invent real-looking values or use demonstration results to retune the model. Actual demo CSVs are ignored by Git.

The template has 54 columns: four metadata columns and 50 ordered model inputs. Every column must be present. Prefer observations with all 50 measurements; otherwise preserve missing measurements as blanks and disclose pipeline imputation. Never invent replacement values. See ../../docs/FEATURES.md.
