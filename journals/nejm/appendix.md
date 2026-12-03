<!--
NEJM SUPPLEMENTARY APPENDIX  ->  manuscript/submission/supplementary.docx
NEJM's rules for the Appendix (stricter than for the manuscript):
- paginated; a table of contents; then a list of investigators (if any); text (methods); figures; tables;
  then references, in that order;
- references are self-contained: the Appendix has its own numbered list (the builder runs citeproc on
  this file separately, so [@key] here is numbered from 1);
- each figure has a title and legend on the same page as the figure ({{ figure() }} does this);
- labels are Table S1, Figure S1 ({{ stab() }}, {{ sfig() }}); never "eTable" (JAMA's form);
- submit as both PDF and Word (export the .docx to PDF in Word after the final build).
Large tables can stay as separate files: they are copied, labelled, to submission/supplementary_tables/.
-->

**Supplementary Appendix**

This appendix has been provided by the authors to give readers additional information about their work.

Supplement to: {{AUTHOR_SURNAMES_ET_AL}}. {{ meta("title") }}.

## Table of Contents

<!-- Keep in step with the headings below; add page numbers after the final build (Word: References >
Table of Contents, or type them from the PDF). -->

Authors and Affiliations\
Supplementary Methods\
Supplementary Statistical Methods\
Supplementary Results\
{{ sfig("cohort_flow") }}\
{{ stab("sensitivity") }}\
Supplementary References

{{ pagebreak() }}

## Authors and Affiliations

{{ authors() }}

{{ affiliations() }}

{{ pagebreak() }}

## Supplementary Methods

### Data Sources and Cohort Assembly

{{SUPPLEMENTARY_METHODS_DATA_SOURCES}} [@example2021cohort]

### Definitions of Exposures and Outcomes

{{SUPPLEMENTARY_METHODS_DEFINITIONS}}

## Supplementary Statistical Methods

<!-- Model specification, covariates, missing data, sensitivity analyses, software with versions.
Observational studies: NEJM also needs the protocol (or IRB description) and the statistical analysis
plan uploaded as separate files. -->

{{SUPPLEMENTARY_STATISTICAL_METHODS}}

## Supplementary Results

The primary analysis included {{ stat("n_participants") }} participants ({{ sfig("cohort_flow") }}). Sensitivity analyses are summarised in {{ stab("sensitivity") }}.

{{ pagebreak() }}

## Supplementary Figures

{{ figure("cohort_flow") }}

{{ pagebreak() }}

## Supplementary Tables

{{ table("sensitivity") }}

{{ pagebreak() }}

## Supplementary References

::: {#refs}
:::
