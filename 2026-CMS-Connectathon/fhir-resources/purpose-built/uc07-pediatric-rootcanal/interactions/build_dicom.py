#!/usr/bin/env python3
"""Writes UC07's three DICOM radiographs from the sample images, with the UIDs of the ImagingStudy files.

    pip install pydicom pillow
    python3 build_dicom.py           writes the files
    python3 build_dicom.py --check   fails if a file differs from what this script writes

The images are Secondary Capture: they were converted from PNG, not taken by a sensor. The same input gives the same bytes.
"""
import io
import json
import sys
from pathlib import Path

from PIL import Image
from pydicom.dataset import Dataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian

HERE = Path(__file__).resolve().parent
SAMPLES = HERE.parents[2] / "sample-images"
PATIENT = json.loads((HERE.parent / "base/patients/patient-joe-castle.json").read_text(encoding="utf-8"))
SECONDARY_CAPTURE = "1.2.840.10008.5.1.4.1.1.7"
IMPLEMENTATION = "2.25.96411803520931724618273964518276354912"
PEDIATRIC = ("Pediatric Dental Practice", "Parker^Mary^Elizabeth^Dr.^DDS")
RESTORATIVE = ("Restorative Dental Practice", "Garcia^Maximilian^^Dr.^DDS")
FILES = [  # ImagingStudy, DICOM file, sample image, description, practice, referring dentist
    ("interaction-01/imagingstudy-periapical.json", "interaction-01/dicom/radiograph-periapical.dcm",
     "sample-radiograph-periapical.png", "Periapical radiograph, tooth #4", PEDIATRIC, ""),
    ("interaction-01/imagingstudy-bitewing.json", "interaction-01/dicom/radiograph-bitewing.dcm",
     "sample-radiograph-bitewing-standin.png", "Bitewing radiograph", PEDIATRIC, ""),
    ("interaction-04/imagingstudy-postop.json", "interaction-04/dicom/radiograph-postop.dcm",
     "sample-radiograph-postop.png", "Post-operative periapical radiograph, tooth #4", RESTORATIVE, PEDIATRIC[1]),
]


def build(study_file, sample, description, practice, referring):
    study = json.loads((HERE / study_file).read_text(encoding="utf-8"))
    series, uid = study["series"][0], next(i["value"] for i in study["identifier"] if i["system"] == "urn:dicom:uid")
    instance = series["instance"][0]
    image = Image.open(SAMPLES / sample)
    assert image.mode == "L", sample
    date, _, time = study["started"].partition("T")

    d = Dataset()
    d.SpecificCharacterSet = "ISO_IR 192"
    d.ImageType = ["DERIVED", "SECONDARY"]
    d.SOPClassUID, d.SOPInstanceUID = SECONDARY_CAPTURE, instance["uid"]
    d.StudyDate, d.StudyTime = date.replace("-", ""), time[:8].replace(":", "")
    d.AccessionNumber = ""
    d.Modality, d.ConversionType = series["modality"]["code"], "WSD"
    d.Manufacturer, d.InstitutionName = "", practice[0]
    d.ReferringPhysicianName = referring
    d.StudyDescription = d.SeriesDescription = description
    d.PerformingPhysicianName = practice[1]
    d.DerivationDescription = "Converted from the watermarked PNG sample"
    name = PATIENT["name"][0]
    d.PatientName = f"{name['family']}^{name['given'][0]}"
    mrn = "pediatricdental" if practice is PEDIATRIC else "restorativedental"
    d.PatientID = next(i["value"] for i in PATIENT["identifier"] if mrn in i["system"])
    d.PatientBirthDate, d.PatientSex = PATIENT["birthDate"].replace("-", ""), PATIENT["gender"][0].upper()
    d.StudyInstanceUID, d.SeriesInstanceUID = uid.removeprefix("urn:oid:"), series["uid"]
    d.Laterality = "R" if "#4" in description else ""
    d.StudyID, d.SeriesNumber, d.InstanceNumber = "", series["number"], instance["number"]
    d.PatientOrientation = ""
    d.ImageComments = "SAMPLE IMAGE, not a patient in this scenario. Source: DenPAR dataset, CC BY 4.0, modified."
    d.SamplesPerPixel, d.PhotometricInterpretation = 1, "MONOCHROME2"
    d.Rows, d.Columns = image.height, image.width
    d.BitsAllocated = d.BitsStored = 8
    d.HighBit, d.PixelRepresentation = 7, 0
    d.BurnedInAnnotation = "YES"
    pixels = image.tobytes()
    d.PixelData = pixels + b"\0" * (len(pixels) % 2)
    d["PixelData"].VR = "OB"

    d.file_meta = FileMetaDataset()
    d.file_meta.MediaStorageSOPClassUID, d.file_meta.MediaStorageSOPInstanceUID = d.SOPClassUID, d.SOPInstanceUID
    d.file_meta.TransferSyntaxUID, d.file_meta.ImplementationClassUID = ExplicitVRLittleEndian, IMPLEMENTATION
    d.file_meta.ImplementationVersionName = "OHIA_UC07"
    out = io.BytesIO()
    d.save_as(out, enforce_file_format=True)
    return out.getvalue()


def main():
    different = []
    for study_file, target, *rest in FILES:
        content, path = build(study_file, *rest), HERE / target
        if "--check" in sys.argv:
            if not path.exists() or path.read_bytes() != content:
                different.append(target)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
            print(target, len(content))
    if different:
        sys.exit("differs from what this script writes: " + ", ".join(different))


if __name__ == "__main__":
    main()
