from django.core.validators import MaxLengthValidator
from django.db import models

from baserow.core.formula.field import FormulaField
from baserow.core.services.models import Service

CORE_CODE_SERVICE_CODE_MAX_LENGTH = 4096
CORE_PYTHON_CODE_SERVICE_CODE_MAX_LENGTH = 64 * 1024


class CoreCodeService(Service):
    """
    A service for executing arbitrary code.
    """

    code = models.TextField(
        blank=True,
        help_text="The code to execute.",
        max_length=CORE_CODE_SERVICE_CODE_MAX_LENGTH,
        validators=[MaxLengthValidator(CORE_CODE_SERVICE_CODE_MAX_LENGTH)],
    )


class CoreCodeServiceInjection(models.Model):
    """
    A value extracted from the dispatch context and injected into the code context.
    """

    service = models.ForeignKey(
        CoreCodeService, on_delete=models.CASCADE, related_name="injections"
    )
    name = models.CharField(
        max_length=255,
        help_text="The variable name to use in the code executor context.",
    )
    formula = FormulaField(
        blank=True,
        help_text="The formula used to extract the variable value from the context.",
    )


class CorePythonCodeService(Service):
    code = models.TextField(
        blank=True,
        help_text="The Python code to execute.",
        max_length=CORE_PYTHON_CODE_SERVICE_CODE_MAX_LENGTH,
        validators=[MaxLengthValidator(CORE_PYTHON_CODE_SERVICE_CODE_MAX_LENGTH)],
    )
    runtime_image = models.ForeignKey(
        "baserow_enterprise.PythonRuntimeImage",
        null=True,
        blank=True,
        db_default=None,
        on_delete=models.PROTECT,
        related_name="services",
    )
    runtime_image_ref = models.CharField(
        max_length=768, blank=True, db_default=""
    )


class CorePythonCodeServiceInjection(models.Model):
    service = models.ForeignKey(
        CorePythonCodeService, on_delete=models.CASCADE, related_name="injections"
    )
    name = models.CharField(
        max_length=255,
        help_text="The variable name to use in the Python context.",
    )
    formula = FormulaField(
        blank=True,
        help_text="The formula used to extract the variable value from the context.",
    )


class CoreXLSFileReaderService(Service):
    """
    A service to read rows from an XLS or XLSX file.
    """

    file = FormulaField(
        blank=True,
        help_text="The XLS or XLSX file to read.",
    )
    sheet_name = FormulaField(
        blank=True,
        help_text="The sheet to read. The first sheet is used when empty.",
    )
    first_line_is_header = models.BooleanField(
        default=True,
        help_text="Whether the first line of the spreadsheet contains column names.",
    )
