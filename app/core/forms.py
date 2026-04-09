from django import forms


class BootstrapFormMixin:
    DATE_INPUT_FORMATS = ("%d/%m/%Y", "%Y-%m-%d")
    DATETIME_INPUT_FORMATS = (
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y %H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget = field.widget
            base_class = widget.attrs.get("class", "")
            if getattr(widget, "input_type", "") == "checkbox":
                widget.attrs["class"] = f"{base_class} form-check-input".strip()
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs["class"] = f"{base_class} form-select".strip()
            else:
                widget.attrs["class"] = f"{base_class} form-control".strip()
                if isinstance(widget, forms.Textarea):
                    widget.attrs.setdefault("rows", 3)

            # Date/DateTime input handling in Brazilian format.
            if isinstance(field, forms.DateField):
                field.input_formats = self.DATE_INPUT_FORMATS
                widget.attrs["placeholder"] = "dd/mm/aaaa"
                widget.attrs["autocomplete"] = "off"
                widget.attrs["inputmode"] = "numeric"
                widget.attrs["data-mask"] = "br-date"
                widget.attrs["maxlength"] = "10"

            if isinstance(field, forms.DateTimeField):
                field.input_formats = self.DATETIME_INPUT_FORMATS
                widget.attrs["placeholder"] = "dd/mm/aaaa hh:mm"
                widget.attrs["autocomplete"] = "off"
                widget.attrs["inputmode"] = "numeric"

            # Phone fields in Brazilian standard.
            if "telefone" in name.lower():
                widget.attrs["placeholder"] = "(00) 00000-0000"
                widget.attrs["autocomplete"] = "off"
                widget.attrs["inputmode"] = "numeric"
                widget.attrs["data-mask"] = "br-phone"
                widget.attrs["maxlength"] = "15"

            # CNPJ/CPF field — supports alphanumeric format (RFB IN 2.229/2024).
            if "cnpj_cpf" in name.lower():
                widget.attrs["placeholder"] = "XX.XXX.XXX/XXXX-XX"
                widget.attrs["autocomplete"] = "off"
                widget.attrs["data-mask"] = "br-cnpj"
                widget.attrs["maxlength"] = "18"


class SpreadsheetImportForm(BootstrapFormMixin, forms.Form):
    arquivo = forms.FileField(
        label="Arquivo da planilha",
        help_text="Formatos suportados: .xls, .xlsx, .ods, .csv, .tsv",
    )
    aba = forms.CharField(
        label="Aba (opcional)",
        required=False,
        help_text="Para arquivos com múltiplas abas, informe o nome exato da aba.",
    )

    def clean_arquivo(self):
        arquivo = self.cleaned_data["arquivo"]
        nome = (arquivo.name or "").lower()
        extensoes = (".xls", ".xlsx", ".ods", ".csv", ".tsv")
        if not nome.endswith(extensoes):
            raise forms.ValidationError(
                "Formato inválido. Envie um arquivo .xls, .xlsx, .ods, .csv ou .tsv."
            )
        return arquivo
