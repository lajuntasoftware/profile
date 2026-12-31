# Professional profile

La Junta's profile form for padel professionals, run with the Registro Profesional de Pádel (RPP), and the admin page where La Junta reads what candidates send.

- Form: https://lajuntasoftware.github.io/profile/
- Admin: https://lajuntasoftware.github.io/profile/admin.html

A candidate fills in the form, adds their own CV and other documents, and sends the profile. The page makes a CV in La Junta's format (PDF) in the candidate's browser and sends it with the answers and documents.

## Files

- `index.html`: the form, the CV sheet on screen, document upload and sending.
- `admin.html`: sign-in, the list of candidates, their documents, status and notes.
- `profile-model.js`: what a profile says, worked out from the answers. The form, the PDF and the admin page all use it.
- `cv-pdf.js`: draws the PDF with jsPDF 2.5.1.
- `lj.png`, `lj-cream.png`, `rpp.png`: logos.
- `fonts/`: Hanken Grotesk Regular and SemiBold (SIL Open Font License 1.1).

## Where the data lives

Supabase project `profile` (organization La Junta, region Europe).

- Table `profiles`: one row per profile sent. Anyone may insert; only admins may read, update or delete.
- Table `admins`: the email addresses that may open the admin page.
- Storage bucket `documents` (private): `<profile id>/la-junta-cv.pdf`, `own-cv.*`, `document-N.*`. Anyone may upload PDF, Word, JPG or PNG up to 10 MB; only admins may read or delete.

The key in the pages is the publishable key. It is meant to be public: row level security decides what it may do. The secret key is never used here.

To give someone access to the admin page, add their address in the Supabase SQL editor: `insert into public.admins (email) values ('name@example.com');`

## Settings

`CONTACT_EMAIL` at the top of the script in `index.html` is the address candidates write to about their data. While it is empty the page shows "address to be confirmed".

## Publishing

GitHub Pages serves the `main` branch from the root folder.

## Careers pages (preview)

`careers.html` (home), `roles.html`, `locations.html`, `offer.html` and `hiring.html` share `careers.css`, `careers-lang.js` and the pictures in `img/`.
They are written by `gen/build.py`: change the text there and run `python3 gen/build.py` to write the five pages again.
The pages are in English. `gen/es.json` holds the Spanish of every text and the build stops if one is missing; the EN / ES switch in the top bar uses it, and a link ending in `?lang=es` opens a page in Spanish.
The maps are `gen/maps/world.svg` and `gen/maps/two.svg`.
All five pages carry `noindex` until they replace the form as the front page.
