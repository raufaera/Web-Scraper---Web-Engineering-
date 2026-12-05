from django import forms


class ScrapeForm(forms.Form):
    url = forms.URLField(label="Website URL")
    tags = forms.MultipleChoiceField(
        choices=[
            ('h1', 'H1'),
            ('h2', 'H2'),
            ('h3', 'H3'),
            ('p', 'Paragraph'),
            ('a', 'Links'),
            ('img', 'Images'),
        ],
        widget=forms.CheckboxSelectMultiple
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['url'].widget.attrs.update({
            'class': 'input',
            'placeholder': 'https://example.com'
        })
        self.fields['tags'].widget.attrs.update({
            'class': 'checkbox-input'
        })