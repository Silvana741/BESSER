import os
import pytest
from besser.generators.delphi import DelphiGenerator


# Use shared fixtures from tests/conftest.py


def test_generates_project_files(simple_library_book_model, tmpdir):
    """One .pas unit per class plus a .dpr and .dproj project file."""
    output_dir = tmpdir.mkdir("output")
    DelphiGenerator(model=simple_library_book_model, output_dir=str(output_dir)).generate()

    files = set(os.listdir(str(output_dir)))
    assert "Library.pas" in files
    assert "Book.pas" in files
    # Project name defaults to the model name (Library_Model).
    assert "Library_Model.dpr" in files
    assert "Library_Model.dproj" in files


def test_unit_has_class_and_properties(simple_library_book_model, tmpdir):
    output_dir = tmpdir.mkdir("output")
    DelphiGenerator(model=simple_library_book_model, output_dir=str(output_dir)).generate()

    with open(os.path.join(str(output_dir), "Book.pas"), encoding="utf-8") as f:
        code = f.read()

    assert "unit Book;" in code
    assert "TBook = class" in code
    # title: str -> string, pages: int -> Integer
    assert "FTitle: string;" in code
    assert "FPages: Integer;" in code
    assert "property Title: string read FTitle write SetTitle;" in code
    assert "property Pages: Integer read FPages write SetPages;" in code
    # setter implementation
    assert "procedure TBook.SetTitle(const Value: string);" in code
    assert "end." in code


def test_type_mapping(library_book_author_model, tmpdir):
    """B-UML primitive types map to the expected Object Pascal types."""
    output_dir = tmpdir.mkdir("output")
    DelphiGenerator(model=library_book_author_model, output_dir=str(output_dir)).generate()

    with open(os.path.join(str(output_dir), "Book.pas"), encoding="utf-8") as f:
        code = f.read()

    # Book has title (str), pages (int), release (date) in the shared fixture.
    assert "string" in code
    assert "Integer" in code
    assert "TDate" in code


def test_program_lists_all_units(simple_library_book_model, tmpdir):
    output_dir = tmpdir.mkdir("output")
    DelphiGenerator(model=simple_library_book_model, project_name="MyLib",
                    output_dir=str(output_dir)).generate()

    with open(os.path.join(str(output_dir), "MyLib.dpr"), encoding="utf-8") as f:
        dpr = f.read()

    assert "program MyLib;" in dpr
    assert "Book in 'Book.pas'" in dpr
    assert "Library in 'Library.pas'" in dpr

    with open(os.path.join(str(output_dir), "MyLib.dproj"), encoding="utf-8") as f:
        dproj = f.read()
    assert "<DCCReference Include=\"Book.pas\"/>" in dproj
    assert "MyLib.dpr" in dproj


def test_camelcase_attribute_name_pascalized(tmpdir):
    """camelCase attribute names get only the first letter capitalized."""
    from besser.BUML.metamodel.structural import (
        DomainModel, Class, Property, StringType,
    )
    addr = Property(name="streetAddress", type=StringType)
    place = Class(name="Place", attributes={addr})
    model = DomainModel(name="Places", types={place})

    output_dir = tmpdir.mkdir("output")
    DelphiGenerator(model=model, output_dir=str(output_dir)).generate()

    with open(os.path.join(str(output_dir), "Place.pas"), encoding="utf-8") as f:
        code = f.read()

    assert "FStreetAddress: string;" in code
    assert "property StreetAddress: string read FStreetAddress write SetStreetAddress;" in code
