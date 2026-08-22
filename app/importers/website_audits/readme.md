# Import Website Audit Data from n8n

Export the data from the n8n workflow as an SQL file using the following
Adminer settings:

- **Datenbank:** none
- **Tabellen:** none
- **Daten:** `INSERT`

Only export data from these tables:

- `website_audit_ai_assessment`
- `website_audit_results`

Store the exported file in:

```text
/imports/website_audits/n8n/
```

## Validate the Import

Run the importer with `--dry-run` first. This checks the import without
committing changes to the database:

```bash
docker compose -f docker-compose.dev.yml exec api \
  python -m app.importers.website_audits.n8n \
  --file /app/imports/website_audits/n8n/n8n_website_audits.sql \
  --dry-run
```

## Run the Import

After the dry run succeeds, execute the actual import:

```bash
docker compose -f docker-compose.dev.yml exec api \
  python -m app.importers.website_audits.n8n \
  --file /app/imports/website_audits/n8n/n8n_website_audits.sql
```
