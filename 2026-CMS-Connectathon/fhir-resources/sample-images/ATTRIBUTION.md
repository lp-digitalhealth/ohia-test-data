# Sample radiographs and photographs: source, license and what was changed

The PNG files in this folder, and the two JPEG photographs described below, are **real dental radiographs and photographs from published, openly licensed research datasets**, marked as samples. They are not synthetic, and they are **not** covered by this repository's Apache 2.0 license. They are licensed **CC BY 4.0**, which requires the credit below to travel with them.

**They do not depict the patients in the use cases.** They were chosen only so that a screen showing "a radiograph" or "a photograph" shows something that looks like one. They do not show the tooth, the diagnosis or the treatment a scenario describes, and no clinical conclusion should be drawn from them.

## Source

- **Dataset:** DenPAR: Annotated Intra-Oral Periapical Radiographs Dataset
- **Creators (as listed on the record):** Rasnayaka, Sumudu; Bandara, Dhanushka Leuke; Jayasundara, Amali; Jayasinghe, Ruwan; Wimalasiri, Chathura; Rathnayake, Piumal; Wijerathne, Shamod; Ragel, Roshan
- **Record:** Zenodo, DOI [10.5281/zenodo.16645076](https://doi.org/10.5281/zenodo.16645076), file `DenPAR Radiographs Dataset.zip` (141,022,635 bytes), downloaded 2026-12-02
- **License stated on the record:** Creative Commons Attribution 4.0 International (`cc-by-4.0`), <https://creativecommons.org/licenses/by/4.0/>
- **Citation the record asks for:** Rasnayaka, S., Leuke Bandara, D., Jayasundara, A. et al. DenPAR: Annotated Intra-Oral Periapical Radiographs Dataset for Machine Learning. Sci Data 12, 1615 (2025). <https://doi.org/10.1038/s41597-025-05906-9>

## Files

| File here | Source file in the dataset | Used in the test data as |
|---|---|---|
| `sample-radiograph-periapical.png` | `Dataset/Testing/Images/107.jpg` | UC07 periapical radiograph (interaction 1) and its copy sent with the prior authorization (interaction 2) |
| `sample-radiograph-bitewing-standin.png` | `Dataset/Testing/Images/74.jpg` | UC07 bitewing radiograph (interactions 1 and 2) and both UC03 bitewings (interaction 3). **It is a periapical radiograph standing in for a bitewing:** no bitewing image under a license this repository can carry was found |
| `sample-radiograph-postop.png` | `Dataset/Testing/Images/100.jpg` | UC07 post-treatment radiograph (interaction 4) |

## The root canal in a front tooth (added 2026-12-29)

- **File:** `sample-radiograph-root-canal-front-tooth.png`, from `Testing/Images/1121.jpg` in the dataset. Used in the test data as the UC04a radiograph after treatment (interaction 4)
- **Dataset:** RCT-PEARL: Annotated periapical radiograph dataset for AI-based quality assessment of root canal obturation
- **Creators (as listed on the record):** Rasnayake, Sumudu; Hewage, Anuruddhi; Jayasinghe, Rasika Manori; Fonseka, Manil; Adhikari, Chandula; Dassanayake, Sandeep; Adikari, Kaumini; Nawinne, Isuru; Ragel, Roshan; Jayasinghe, Ruwan
- **Record:** Zenodo, DOI [10.5281/zenodo.24033967](https://doi.org/10.5281/zenodo.24033967), file `Dataset.zip` (179,714,702 bytes), downloaded 2026-12-29
- **License stated on the record:** Creative Commons Attribution 4.0 International, <https://creativecommons.org/licenses/by/4.0/>
- **Changes:** as below, with "Source: RCT-PEARL dataset" in the caption strip
- **Checked:** the license, the creators, and that the record calls the radiographs anonymized. No name or date is visible in the image
- **Not checked:** the authors' statements on ethics approval and consent; and which tooth it is. It looks like the upper left central incisor (#9). A dentist should confirm that
- **Owner decision (2026-12-29):** this image, out of three

## The two photographs of front teeth (added 2026-12-29)

- **Files:** `intraoral-photo-1.jpg` (the whole view) and `intraoral-photo-2.jpg` (a part of the same photograph, around tooth #9), in `uc04a-teledentistry-commercial/interactions/interaction-01/arex-payloads/`. Both are made from `SANO/412 - SI.JPG` in the dataset ("sano" means healthy)
- **Dataset:** MIO (My Intraoral Images): Open Access Image Dataset
- **Creators (as listed on the record):** Izquierdo Vega, Jeannett Alejandra; Pintado Brito, Sergio David; Izquierdo-Vega, Alelí Julieta; Angeles Espinosa, Iriana Yunuen; Sánchez-Gutiérrez, Manuel; Ortega-Palacios, Rocio; Santander, Fredy; Madrigal Santillan, Eduardo Osiris
- **Record:** Zenodo, DOI [10.5281/zenodo.22047269](https://doi.org/10.5281/zenodo.22047269), file `SANO.zip` (433,825,820 bytes), downloaded 2026-12-29. The record asks to cite DOI 10.5281/zenodo.21140854
- **License stated on the record:** Creative Commons Attribution 4.0 International, <https://creativecommons.org/licenses/by/4.0/>
- **Consent, as the record states it:** adults aged 18 to 65 gave informed consent for the use of their anonymised images for research purposes, and an ethics committee approved the study
- **Changes:** cut, scaled to 1,200 pixels wide, a "SAMPLE" watermark and a caption strip added, saved as JPEG. The teeth and gums are not altered
- **What it does not show:** a sick tooth. The scenario's pulpitis is not visible in it, and a clinic's camera took it, not a phone
- **Checked:** no face, name, date or camera data is in the files
- **Owner decision (2026-12-29):** a realistic sample image, not a drawing

## DICOM copies

`uc07-pediatric-rootcanal/interactions/interaction-01/dicom/` and `interaction-04/dicom/` hold the three images as DICOM files, made by `build_dicom.py`. The pixels are the same. The license and the credit are the same, and stand in the Image Comments of each file. The name in the header is the fictional patient's.

## Changes made to each image

Converted to 8-bit greyscale, scaled to 1,000 pixels wide, a diagonal "SAMPLE" watermark added, a caption strip added along the bottom ("SAMPLE IMAGE - not a patient in this scenario. Source: DenPAR dataset, CC BY 4.0, modified."), and saved as PNG. The dataset's annotations and masks are not used.

## What was and was not checked (2026-12-02)

- **Checked:** the license and creators on the Zenodo record itself.
- **Not checked:** the dataset article's statements on ethics approval, patient consent and de-identification. The article page could not be opened from the environment where this work was done. The radiographs carry no names, dates or other identifiers that could be seen in the images used. **A project owner should read the article's ethics statement before these images are shown publicly.**
- **Owner decision (2026-12-02):** de-identified radiographs from an openly licensed research dataset, marked "SAMPLE", may be used in place of the earlier 8 by 8 pixel placeholders.

## Not replaced

- A bitewing dataset was found (Mendeley Data, DOI 10.17632/4fbdxs7s7w.1) but its license is CC BY-NC 3.0 (non-commercial), so it was not used.
