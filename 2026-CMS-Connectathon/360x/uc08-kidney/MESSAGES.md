# The messages, in readable form

Written by `tools/build.py`. Do not edit. HL7 v2 separates segments with a carriage return; here each is on its own line.

## Referral request, coded

[`01-request-coded/`](01-request-coded/), sent 2027-02-02 11:00 (Cincinnati time)

```
MSH|^~\&||The Kidney and Hypertension Center^2.999.360.8.1^ISO||Northside Health Center^2.999.360.8.2^ISO|20270202160000+0000||OMG^O19^OMG_O19|KHC-1001|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
IN1|1|^Humana Medicare Advantage|HUMANA^^^&2.999.360.8.3&ISO^XX|Humana||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
IN1|2|^Supplemental dental benefit|73288^^^&2.999.360.8.3&ISO^NIIP|Humana Dental||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
ORC|NW|REF-2027-008^^2.999.360.8.1.2^ISO||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
TQ1||||||||20270216
OBR||REF-2027-008^^2.999.360.8.1.2^ISO||57133-1^Referral note^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI|||||||||||||||^Oral evaluation before kidney transplant. Please examine, treat any oral infection, and report your findings and treatment through this referral.
```

## The same request: text in the sections

[`02-request-semi-structured/`](02-request-semi-structured/), sent 2027-02-02 11:00 (Cincinnati time)

```
MSH|^~\&||The Kidney and Hypertension Center^2.999.360.8.1^ISO||Northside Health Center^2.999.360.8.2^ISO|20270202160000+0000||OMG^O19^OMG_O19|KHC-1002|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
IN1|1|^Humana Medicare Advantage|HUMANA^^^&2.999.360.8.3&ISO^XX|Humana||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
IN1|2|^Supplemental dental benefit|73288^^^&2.999.360.8.3&ISO^NIIP|Humana Dental||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
ORC|NW|REF-2027-008^^2.999.360.8.1.2^ISO||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
TQ1||||||||20270216
OBR||REF-2027-008^^2.999.360.8.1.2^ISO||57133-1^Referral note^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI|||||||||||||||^Oral evaluation before kidney transplant. Please examine, treat any oral infection, and report your findings and treatment through this referral.
```

## The same request: one block of text in a C-CDA. Not standard 360X

[`03a-request-text-in-ccda/`](03a-request-text-in-ccda/), sent 2027-02-02 11:00 (Cincinnati time)

```
MSH|^~\&||The Kidney and Hypertension Center^2.999.360.8.1^ISO||Northside Health Center^2.999.360.8.2^ISO|20270202160000+0000||OMG^O19^OMG_O19|KHC-1003|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
IN1|1|^Humana Medicare Advantage|HUMANA^^^&2.999.360.8.3&ISO^XX|Humana||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
IN1|2|^Supplemental dental benefit|73288^^^&2.999.360.8.3&ISO^NIIP|Humana Dental||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
ORC|NW|REF-2027-008^^2.999.360.8.1.2^ISO||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
TQ1||||||||20270216
OBR||REF-2027-008^^2.999.360.8.1.2^ISO||57133-1^Referral note^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI|||||||||||||||^Oral evaluation before kidney transplant. Please examine, treat any oral infection, and report your findings and treatment through this referral.
```

## The same request: a PDF in a C-CDA. Not standard 360X

[`03b-request-pdf-in-ccda/`](03b-request-pdf-in-ccda/), sent 2027-02-02 11:00 (Cincinnati time)

```
MSH|^~\&||The Kidney and Hypertension Center^2.999.360.8.1^ISO||Northside Health Center^2.999.360.8.2^ISO|20270202160000+0000||OMG^O19^OMG_O19|KHC-1004|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
IN1|1|^Humana Medicare Advantage|HUMANA^^^&2.999.360.8.3&ISO^XX|Humana||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
IN1|2|^Supplemental dental benefit|73288^^^&2.999.360.8.3&ISO^NIIP|Humana Dental||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
ORC|NW|REF-2027-008^^2.999.360.8.1.2^ISO||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
TQ1||||||||20270216
OBR||REF-2027-008^^2.999.360.8.1.2^ISO||57133-1^Referral note^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI|||||||||||||||^Oral evaluation before kidney transplant. Please examine, treat any oral infection, and report your findings and treatment through this referral.
```

## The same request: a plain letter beside the order. Not standard 360X

[`03c-request-plain-letter/`](03c-request-plain-letter/), sent 2027-02-02 11:00 (Cincinnati time)

```
MSH|^~\&||The Kidney and Hypertension Center^2.999.360.8.1^ISO||Northside Health Center^2.999.360.8.2^ISO|20270202160000+0000||OMG^O19^OMG_O19|KHC-1005|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
IN1|1|^Humana Medicare Advantage|HUMANA^^^&2.999.360.8.3&ISO^XX|Humana||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
IN1|2|^Supplemental dental benefit|73288^^^&2.999.360.8.3&ISO^NIIP|Humana Dental||||||||20270101|20271231||||SEL^Self^HL70063|||||||||||||||||||H12345678
ORC|NW|REF-2027-008^^2.999.360.8.1.2^ISO||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
TQ1||||||||20270216
OBR||REF-2027-008^^2.999.360.8.1.2^ISO||57133-1^Referral note^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI|||||||||||||||^Oral evaluation before kidney transplant. Please examine, treat any oral infection, and report your findings and treatment through this referral.
```

## The dentist accepts

[`04-accept/`](04-accept/), sent 2027-02-02 11:30 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270202163000+0000||OSU^O51^OSU_O51|NS-2001|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
ORC|OK|REF-2027-008^^2.999.360.8.1.2^ISO|||IP
```

## Appointment booked for 2027-02-04 10:00

[`05-appointment-booked/`](05-appointment-booked/), sent 2027-02-02 11:30 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270202163000+0000||SIU^S12^SIU_S12|NS-2002|P|2.5.1|||NE|NE|||||360X
SCH||NS-APT-20270204-01^^2.999.360.8.2.2^ISO||||57133-1^^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||^Referral Coordinator||||^SYSTEM||||||REF-2027-008^^2.999.360.8.1.2^ISO
TQ1|||||||20270204150000+0000
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
RGS|1|A
AIP|1|A|1000000087^Okafor^Samuel^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
```

## Interim result: findings, plan and questions

[`06-interim-result/`](06-interim-result/), sent 2027-02-04 11:15 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270204161500+0000||OSU^O51^OSU_O51|NS-2003|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
ORC|SC|REF-2027-008^^2.999.360.8.1.2^ISO|||A
```

## Outcome: treatment complete, no active oral infection

[`07-outcome/`](07-outcome/), sent 2027-03-16 11:30 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270316153000+0000||OSU^O51^OSU_O51|NS-2004|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
ORC|SC|REF-2027-008^^2.999.360.8.1.2^ISO|||CM
```

## Variant: declined at once

[`08a-decline/`](08a-decline/), sent 2027-02-02 11:30 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270202163000+0000||OSU^O51^OSU_O51|NS-2101|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
ORC|UA|REF-2027-008^^2.999.360.8.1.2^ISO|||CA|||||||||||^Unable to schedule the patient within the time requested
```

## Variant: declined after accepting

[`08b-decline-after-accept/`](08b-decline-after-accept/), sent 2027-02-09 09:00 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270209140000+0000||OSU^O51^OSU_O51|NS-2102|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
ORC|UA|REF-2027-008^^2.999.360.8.1.2^ISO|||CA|||||||||||^Cannot contact patient
```

## Variant: appointment moved to 2027-02-09 10:00

[`08c-appointment-rescheduled/`](08c-appointment-rescheduled/), sent 2027-02-03 09:00 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270203140000+0000||SIU^S13^SIU_S12|NS-2103|P|2.5.1|||NE|NE|||||360X
SCH||NS-APT-20270204-01^^2.999.360.8.2.2^ISO||||57133-1^^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||^Referral Coordinator||||^SYSTEM||||||REF-2027-008^^2.999.360.8.1.2^ISO
TQ1|||||||20270209150000+0000
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
RGS|1|U
AIP|1|U|1000000087^Okafor^Samuel^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
```

## Variant: appointment cancelled

[`08d-appointment-cancelled/`](08d-appointment-cancelled/), sent 2027-02-03 09:00 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270203140000+0000||SIU^S15^SIU_S12|NS-2104|P|2.5.1|||NE|NE|||||360X
SCH||NS-APT-20270204-01^^2.999.360.8.2.2^ISO||||57133-1^^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||^Referral Coordinator||||^SYSTEM||||||REF-2027-008^^2.999.360.8.1.2^ISO
TQ1|||||||20270204150000+0000
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
RGS|1|D
AIP|1|D|1000000087^Okafor^Samuel^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
```

## Variant: patient did not come

[`08e-no-show/`](08e-no-show/), sent 2027-02-04 12:00 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270204170000+0000||SIU^S26^SIU_S12|NS-2105|P|2.5.1|||NE|NE|||||360X
SCH||NS-APT-20270204-01^^2.999.360.8.2.2^ISO||||57133-1^^LN^^^^^^^^^^^2.16.840.1.113883.6.1||||||||||^Referral Coordinator||||^SYSTEM||||||REF-2027-008^^2.999.360.8.1.2^ISO
TQ1|||||||20270204150000+0000
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
RGS|1|D
AIP|1|D|1000000087^Okafor^Samuel^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI
```

## Variant: the kidney practice asks to cancel

[`08f-cancel-request/`](08f-cancel-request/), sent 2027-02-03 09:00 (Cincinnati time)

```
MSH|^~\&||The Kidney and Hypertension Center^2.999.360.8.1^ISO||Northside Health Center^2.999.360.8.2^ISO|20270203140000+0000||OSU^O51^OSU_O51|KHC-1101|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
ORC|CA|REF-2027-008^^2.999.360.8.1.2^ISO|||CA|||||||1000000048^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI||||^Patient chose another dentist
```

## Variant: the dentist confirms the cancellation

[`08g-cancel-confirmed/`](08g-cancel-confirmed/), sent 2027-02-03 10:00 (Cincinnati time)

```
MSH|^~\&||Northside Health Center^2.999.360.8.2^ISO||The Kidney and Hypertension Center^2.999.360.8.1^ISO|20270203150000+0000||OSU^O51^OSU_O51|NS-2106|P|2.5.1|||NE|NE|||||360X
PID|1||KHC-0061142^^^&2.999.360.8.1.1&ISO^MR~NS-0048821^^^&2.999.360.8.2.1&ISO^MR||Brooks^Angela^^^^^L||19680912|F|||2714 Hackberry Street^^Cincinnati^OH^45206^USA^H||^PRN^PH^^1^513^5550142
ORC|CR|REF-2027-008^^2.999.360.8.1.2^ISO|||CA
```
