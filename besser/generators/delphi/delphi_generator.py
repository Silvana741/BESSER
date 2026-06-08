"""
This module defines the `DelphiGenerator` class, which generates an Object Pascal
(Delphi/Lazarus) project from a B-UML domain model using Jinja2 templates.

For every class in the model a self-contained ``<ClassName>.pas`` unit is emitted
(with a private backing field and a published ``property`` per attribute). In
addition a ``<project>.dpr`` program file and a ``<project>.dproj`` MSBuild manifest
are produced so the generated output opens and compiles directly in the Delphi IDE.
"""
import os
from jinja2 import Environment, FileSystemLoader
from besser.BUML.metamodel.structural import DomainModel
from besser.generators import GeneratorInterface


class DelphiGenerator(GeneratorInterface):
    """
    Generate a Delphi project (Object Pascal) from a B-UML domain model.

    Usage:
        generator = DelphiGenerator(model=my_domain_model, project_name="Library",
                                    output_dir="output/")
        generator.generate()

    Attributes:
        model (DomainModel): The domain model used for code generation.
        project_name (str): Name of the generated Delphi project (``.dpr``/``.dproj``).
        output_dir (str): Directory where the generated code is saved. Defaults to None.
    """

    def __init__(self, model: DomainModel, project_name: str = None, output_dir: str = None):
        super().__init__(model, output_dir)
        self.project_name: str = project_name or (model.name if model and model.name else "GeneratedProject")
        templates_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
        self.env = Environment(
            loader=FileSystemLoader(templates_path),
            trim_blocks=True,
            lstrip_blocks=True,
            extensions=['jinja2.ext.do'],
        )
        # First-letter-only capitalization (str.capitalize lowercases the rest,
        # which would mangle camelCase attribute names such as "locatedIn").
        self.env.filters['pascal'] = lambda s: s[:1].upper() + s[1:] if s else s

    @property
    def project_name(self) -> str:
        """str: Name of the generated Delphi project."""
        return self.__project_name

    @project_name.setter
    def project_name(self, project_name: str):
        self.__project_name = project_name

    def generate(self):
        """
        Generate the Delphi project. Produces one ``<ClassName>.pas`` unit per class
        plus ``<project_name>.dpr`` and ``<project_name>.dproj`` in the output directory.
        If no output directory was specified, the code is stored in ``<cwd>/output``.
        """
        # Deterministic ordering (parents before children) for stable output.
        classes = self.model.classes_sorted_by_inheritance()
        unit_names = [cls.name for cls in classes]

        unit_template = self.env.get_template('delphi_unit.pas.j2')
        for class_obj in classes:
            file_path = self.build_generation_path(file_name=class_obj.name + ".pas")
            with open(file_path, mode="w", encoding="utf-8") as f:
                f.write(unit_template.render(class_obj=class_obj))
            print("Code generated in the location: " + file_path)

        program_template = self.env.get_template('delphi_program.dpr.j2')
        dpr_path = self.build_generation_path(file_name=self.project_name + ".dpr")
        with open(dpr_path, mode="w", encoding="utf-8") as f:
            f.write(program_template.render(project_name=self.project_name, unit_names=unit_names))
        print("Code generated in the location: " + dpr_path)

        project_template = self.env.get_template('delphi_project.dproj.j2')
        dproj_path = self.build_generation_path(file_name=self.project_name + ".dproj")
        with open(dproj_path, mode="w", encoding="utf-8") as f:
            f.write(project_template.render(project_name=self.project_name, unit_names=unit_names))
        print("Code generated in the location: " + dproj_path)
