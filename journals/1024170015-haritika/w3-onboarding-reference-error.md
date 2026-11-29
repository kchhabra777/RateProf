# Week 3 : Onboarding Page Crashes with a ReferenceError

# Undeclared State

## Error:

New students could not finish onboarding. The page went
blank and the browser console showed:

> Uncaught ReferenceError: yearOfStudy is not defined
>     at StudentOnboarding (StudentOnboarding.jsx)

## Relevant Context

While adding automatic year detection from the roll number,
the onboarding form started using `yearOfStudy`, an error
message and a loading flag:

``` jsx
setYearOfStudy(year);
/* ... */
{error && <p className="form-error">{error}</p>}
<button disabled={loading}>Continue</button>
```

but the matching `useState` declarations had been left out.

## Key Observation

Vite builds the page without complaint, because an
undeclared variable is only a problem when that line runs.
The crash appeared on the first render for every new
student, so it hit exactly the people trying to sign up.

## Solution

Declare the missing state with sensible defaults:

``` jsx
const [yearOfStudy, setYearOfStudy] = useState(3);
const [error, setError] = useState('');
const [loading, setLoading] = useState(false);
```

**Because**

Each piece of UI state needs its own `useState`. A linter
rule such as `no-undef` (or TypeScript) catches this at
build time, and every change to the sign-up flow should be
clicked through once as a brand-new user before it ships.
