"""Peewee table definitions (ORM layer).

All Peewee ORM models live here so that the :mod:`domain` and
:mod:`application` layers remain free of Peewee imports.

Models bind to a :class:`~peewee.DatabaseProxy` at import time so that
the concrete database can be supplied later by the composition root
(:func:`container.build_container`) or by standalone scripts
(:mod:`scripts.import_from_json` and :mod:`scripts.export_to_json`).
This avoids a global database singleton.
"""

from peewee import (
    BooleanField,
    CharField,
    CompositeKey,
    DatabaseProxy,
    DateField,
    DoubleField,
    ForeignKeyField,
    Model,
    TextField,
)

database_proxy = DatabaseProxy()


class BaseModel(Model):
    """Base Peewee model that binds every table to the application database."""

    class Meta:
        database = database_proxy


class Article(BaseModel):
    """Represents a scientific article referenced in the encyclopedia.

    An article is associated with one or more models through the
    ModelArticle relationship table. Each article must have a unique
    name, an author, and a publication date.
    """

    name = CharField(max_length=100, primary_key=True)
    author = CharField(max_length=100)
    date = DateField()

    def __str__(self) -> str:
        """Returns the string representation of the article."""
        return self.name


class Compartment(BaseModel):
    """Represents a model's compartment in the encyclopedia.

    A compartment is associated with one or more models through the
    ModelCompartment relationship table. Each compartment must have a unique
    name and an expression.
    """

    name = CharField(max_length=100, primary_key=True)

    def __str__(self) -> str:
        """Returns the string representation of the compartment."""
        return self.name


class Data(BaseModel):
    """Represents a model's experimental data in the encyclopedia.

    A data is associated with one or more models through the
    ModelData relationship table. Each data must have a unique name,
    a place where it was obtained and a date when it was obtained.
    """

    name = CharField(max_length=100, primary_key=True)
    place = TextField()
    date = DateField()
    source = CharField(null=True)

    def __str__(self) -> str:
        """Returns the string representation of the data."""
        return self.name


class Param(BaseModel):
    """Represents a model's param in the encyclopedia.

    A param is associated with one or more models through the
    ModelParam relationship table. Each param must have a unique name.
    """

    name = CharField(max_length=100, primary_key=True)

    def __str__(self) -> str:
        """Returns the string representation of the param."""
        return self.name


class Situation(BaseModel):
    """Represents a model's situation (case of use) in the encyclopedia.

    A situation is associated with one or more models through the
    ModelSituation relationship table. Each situation must have a unique
    name, and a description.
    """

    name = CharField(max_length=100, primary_key=True)
    description = TextField()

    def __str__(self) -> str:
        """Returns the string representation of the situation."""
        return self.name


class Model(BaseModel):
    """Represents a mathematical model in the encyclopedia.

    A model is the central entity of the system. Each model has a unique
    name and can be associated with multiple related entities:
        - Compartments (through ModelCompartment)
        - Parameters (through ModelParam)
        - Article (direct foreign key)
        - Situation (direct foreign key)
        - Data (optional direct foreign key)

    The model name serves as its primary key and must be unique across
    the entire system.
    """

    name = CharField(max_length=100, primary_key=True)
    article = ForeignKeyField(Article, backref="models", on_delete="SET NULL", index=True)
    situation = ForeignKeyField(Situation, backref="models", on_delete="SET NULL", index=True)
    data = ForeignKeyField(Data, null=True, backref="models", on_delete="SET NULL", index=True)

    def __str__(self) -> str:
        """Returns the string representation of the model."""
        return self.name


class ModelCompartment(BaseModel):
    """Represents the relationship between models and compartments.

    This junction table connects a mathematical model to its associated
    compartments.

    The relationship defines the structural decomposition of a model
    into its constituent compartments.
    """

    model = ForeignKeyField(Model, backref="compartments")
    compartment = ForeignKeyField(Compartment, backref="models")
    expression = TextField()

    class Meta:
        primary_key = CompositeKey("model", "compartment")


class ModelParam(BaseModel):
    """Represents the relationship between models and parameters.

    This junction table connects a mathematical model to its parameters,
    storing additional metadata about each relationship.
    """

    model = ForeignKeyField(Model, backref="params")
    param = ForeignKeyField(Param, backref="models")

    linear = BooleanField()
    meaning = TextField()
    symbol = CharField(max_length=100)
    min_value = DoubleField(null=True)
    max_value = DoubleField(null=True)

    class Meta:
        primary_key = CompositeKey("model", "param")
