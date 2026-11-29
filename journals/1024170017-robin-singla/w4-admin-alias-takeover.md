# Week 4 : A "+admin" Email Alias Grants the Admin Role

# Role Detection from Email

## Error:

A security review found that any student could become an
administrator by signing up with an address like:

``` text
anystudent_be24+admin@thapar.edu
```

Thapar mail delivers `+alias` addresses to the normal
inbox, so the OTP arrived and the account was created with
the `ADMIN` role.

## Relevant Context

Roles are detected from the email. The admin check, added
to make testing easier, also looked at the part after `+`:

``` javascript
const adminEmails = ["doaa", "dosa", "admin"];
const baseLocalPart = localPart.split("+")[0];
const aliasPart = localPart.includes("+") ? localPart.split("+")[1] : "";
if (adminEmails.includes(baseLocalPart) || adminEmails.includes(aliasPart)) {
  role = "ADMIN";
}
```

## Key Observation

The alias is chosen by the user, so it can never decide
privileges. Aliases also let one person hold many accounts
and bypass the one-review-per-course rule.

## Solution

Reject aliases outright, and take admins only from an
explicit list in the server environment:

``` javascript
if (localPart.includes("+")) {
  throw new Error("Please use your primary @thapar.edu address without a '+' alias.");
}
const adminEmails = (process.env.ADMIN_EMAILS ||
  "doaa@thapar.edu,dosa@thapar.edu,admin@thapar.edu")
  .split(",").map((e) => e.trim().toLowerCase()).filter(Boolean);
if (adminEmails.includes(normalized)) role = "ADMIN";
```

**Because**

Privileges must come from data the user cannot control. A
shortcut added for testing stayed in production and turned
into an account-takeover path; an allow-list kept in
configuration removes the guesswork.
