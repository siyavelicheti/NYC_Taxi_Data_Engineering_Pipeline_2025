# ADF Starter Templates

Import the JSON templates in ADF Studio, then bind factory-specific linked services, datasets, ADLS sinks and pagination rules. The templates are intentionally marked as starter assets because ADF REST/HTTP pagination and sink serialization depend on the selected connector and factory configuration.

Pipeline parameters: `datasetId`, `year`, `months`.
ForEach iterates the supplied month list. Month values are formatted as two digits for the source path/window. Validate API response pagination in ADF before scheduling all 12 months.
