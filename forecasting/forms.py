from django import forms
from django.contrib.auth import get_user_model
from .models import SalesData, Forecast, ForecastModel

User = get_user_model()

class SalesDataForm(forms.ModelForm):
    class Meta:
        model = SalesData
        fields = ['product', 'date', 'quantity_sold', 'unit_price']
        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-select'
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'quantity_sold': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': '0'
            }),
            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01',
                'placeholder': '0.00'
            }),
        }

    def clean_quantity_sold(self):
        quantity = self.cleaned_data['quantity_sold']
        if quantity <= 0:
            raise forms.ValidationError('Quantity sold must be greater than zero.')
        return quantity

    def clean_unit_price(self):
        unit_price = self.cleaned_data['unit_price']
        if unit_price <= 0:
            raise forms.ValidationError('Unit price must be greater than zero.')
        return unit_price

class ForecastForm(forms.ModelForm):
    class Meta:
        model = Forecast
        fields = ['product', 'model_type', 'forecast_date', 'predicted_quantity']
        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-select'
            }),
            'model_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'forecast_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'predicted_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0'
            }),
        }

    def clean_predicted_quantity(self):
        quantity = self.cleaned_data['predicted_quantity']
        if quantity < 0:
            raise forms.ValidationError('Predicted quantity cannot be negative.')
        return quantity

class ForecastModelForm(forms.ModelForm):
    class Meta:
        model = ForecastModel
        fields = ['name', 'model_type', 'product', 'parameters']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter model name'
            }),
            'model_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'product': forms.Select(attrs={
                'class': 'form-select'
            }),
            'parameters': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter model parameters as JSON (optional)'
            }),
        }

    def clean_parameters(self):
        parameters = self.cleaned_data['parameters']
        if parameters:
            try:
                import json
                json.loads(parameters)
            except json.JSONDecodeError:
                raise forms.ValidationError('Parameters must be valid JSON format.')
        return parameters 