# Bioscience Placement Tracker 2027/28 (UK & Ireland)

An independent, student-built tracker of year-long industrial placements for bioscience students across the UK and Ireland, including Northern Ireland.

**View the tracker:** https://matthewmeredith4-bit.github.io/BioPlacement-Tracker/

## What it does

- Lists over 300 placement-year roles from around 150 employers, with 34 in Northern Ireland
- Filter by sector, type of role, degree subject, location and status
- Map of where roles are based
- Deadlines by month, with calendar reminders you can download
- A personal shortlist, saved only in your own browser

## Things to know

- This is an early draft and is not an official university resource.
- It does not cover every employer yet.
- Some closing dates are estimates based on last year's cycle. These are labelled "Expected".
- Employers can change dates without notice, so always check the employer's own page before applying.

## Suggest a role or report a problem

Email matthewmeredith4@gmail.com with the employer, role title, closing date and a link to the advert. Every suggestion is checked before it is added.

Built by Matthew Meredith, BSc Biological Sciences with Professional Studies.

## Maintaining it

The listings live in [`data/placements.csv`](data/placements.csv). Edit that file (on github.com is fine) and a free GitHub Actions job validates it and rebuilds the page. The same job runs every Monday to close past deadlines and check links. No AI or paid services are needed. See [`data/README.md`](data/README.md) for the columns and [`docs/NEXT.md`](docs/NEXT.md) for what's next.
