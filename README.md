# Professional profile

La Junta's profile form for padel professionals, run with the Registro Profesional de Pádel (RPP).

A candidate fills in the form, downloads a CV as a PDF and emails it to La Junta. The PDF is made in the candidate's browser; the page sends nothing to a server.

## Files

- `index.html`: the form, the CV sheet on screen and the page logic. `cvData()` decides what the PDF shows.
- `cv-pdf.js`: draws the PDF with jsPDF 2.5.1.
- `lj.png`, `lj-cream.png`, `rpp.png`: logos.
- `fonts/`: Hanken Grotesk Regular and SemiBold (SIL Open Font License 1.1).

## Settings

The address that receives profiles is `SEND_TO` at the top of the script in `index.html`. While it is empty the page shows "address to be confirmed".

## Publishing

GitHub Pages serves the `main` branch from the root folder.
