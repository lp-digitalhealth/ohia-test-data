# UC08-I7: Prior Authorization

**Applies to:** UC08A only.

**Corresponds to:** 2027-03-17, 09:00 through 2027-03-19, 13:00.

## What happens

At 09:00 on 2027-03-17, Dr. Voss's office submits the prior authorization for the transplant to Humana, with the oral evaluation report from Interaction 6 attached.

Humana approves it on 2027-03-19. Dr. Voss then refers Angela to the transplant center, which confirms the authorization is approved.

## Why this matters for testing

1. Dr. Voss's office submits the prior authorization with the oral evaluation report attached.
2. The oral evaluation report Humana receives identifies Dr. Okafor as its author.
3. Humana returns an approval with an authorization number.

Humana's requirements are assumed. The attachment method is either CDex `$submit-attachment` or ARex.

## What's deliberately NOT part of this interaction

- The referral to the transplant center (step 10, out of scope).
- Prior authorization for the dental services.
- UC08B.
