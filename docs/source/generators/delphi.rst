Delphi Generator
================

This code generator produces an Object Pascal (Delphi/Lazarus) project from a
:doc:`../buml_language/model_types/structural`. For every class in the model a
self-contained ``<ClassName>.pas`` unit is emitted, with a private backing field
and a published ``property`` (plus its ``Set`` accessor) for each attribute. In
addition, a ``<project>.dpr`` program file and a ``<project>.dproj`` manifest are
generated so the output opens and compiles directly in the Delphi IDE.

To generate the code, create a ``DelphiGenerator`` object, provide the
:doc:`../buml_language/model_types/structural`, and call the ``generate`` method:

.. code-block:: python

    from besser.generators.delphi import DelphiGenerator

    generator: DelphiGenerator = DelphiGenerator(model=library_model, project_name="Library")
    generator.generate()

The generated files are written to the ``<<current_directory>>/output`` folder
(or to ``output_dir`` if provided). If ``project_name`` is omitted, the domain
model name is used. A generated unit looks as follows:

.. code-block:: pascal

    unit Book;

    interface

    uses
      System.SysUtils;

    type
      TBook = class
      private
        FTitle: string;
        FPages: Integer;
        procedure SetTitle(const Value: string);
        procedure SetPages(const Value: Integer);
      public
        property Title: string read FTitle write SetTitle;
        property Pages: Integer read FPages write SetPages;
      end;

    implementation

    procedure TBook.SetTitle(const Value: string);
    begin
      FTitle := Value;
    end;

    procedure TBook.SetPages(const Value: Integer);
    begin
      FPages := Value;
    end;

    end.

Type mapping
------------

B-UML primitive data types are mapped to Object Pascal types as follows:

============== ==================
B-UML type     Object Pascal type
============== ==================
``str``        ``string``
``text``       ``string``
``int``        ``Integer``
``float``      ``Double``
``bool``       ``Boolean``
``date``       ``TDate``
``datetime``   ``TDateTime``
``time``       ``TTime``
``uuid``       ``TGUID``
============== ==================

.. note::

   This first version generates class attributes as published properties.
   Inheritance, associations, and enumerations are planned for future releases.
