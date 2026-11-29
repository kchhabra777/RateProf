# Week 3 : Students Placed in the Wrong Year of Study

# Roll Number Year Mapping

## Error:

Third-year students (roll numbers starting `1024`) were
shown as second year during onboarding, so the teachers
offered for review came from the wrong year's timetable.

## Relevant Context

The year of study is derived from the roll number prefix:
`1024170001` → year code `24`. The first mapping was:

``` javascript
if (yrCode === "25" || yrCode === "26") year = 1;
else if (yrCode === "24") year = 2;
else if (yrCode === "23") year = 3;
else if (yrCode === "22") year = 4;
```

## Key Observation

The table was written for the previous academic year. In
2026-27 the batch admitted in 2026 is first year, so every
code was off by one, and `25` was wrongly lumped in with
first year.

## Solution

Map each admission year to the current year of study, and
handle codes outside the table:

``` javascript
if (yrCode === "26") year = 1;
else if (yrCode === "25") year = 2;
else if (yrCode === "24") year = 3;
else if (yrCode === "23") year = 4;
else if (parseInt(yrCode, 10) < 23) year = 4;
else year = 1;
```

**Because**

Year of study depends on the admission year *and* the
current academic year, so a fixed table goes stale every
July. Course eligibility depends on this value, so a wrong
year silently shows the wrong teachers. The mapping has to
be revisited at the start of every academic year.
