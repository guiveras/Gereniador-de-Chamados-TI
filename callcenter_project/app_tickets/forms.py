from django import forms
from .models import Ticket, Comment, Category, Attachment 
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model

User = get_user_model()

# --- NOVO: Formulário de Anexo (para ser usado na Detail View) ---
class AttachmentForm(forms.ModelForm):
    class Meta:
        model = Attachment
        fields = ['file']
        labels = {'file': 'Selecionar Arquivo'}

# Formulário de Chamado (Adiciona campo Categoria)
class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        # Inclui o novo campo 'category'
        fields = ['title', 'description', 'priority', 'status', 'assigned_to', 'category'] 

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']

# --- NOVO: Formulário de Registro (Pede Username, Senha E Email) ---
class RegisterForm(UserCreationForm):
    # Campo Email, agora OBRIGATÓRIO no registro
    email = forms.EmailField(
        label="Endereço de E-mail",
        max_length=254,
        required=True, 
        widget=forms.EmailInput(attrs={'autocomplete': 'email'})
    )
    
    # Define quais campos são solicitados no cadastro
    class Meta(UserCreationForm.Meta):
        fields = ('username', 'email', 'password', 'password2')

# Formulário de Login (Permanece para autenticação flexível)
class EmailAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Renomeia o campo padrão 'username' para ser mais amigável
        self.fields['username'].label = "E-mail / Usuário"
        self.fields['username'].widget.attrs['placeholder'] = "Digite seu e-mail ou nome de usuário"

    def clean_username(self):
        username = self.cleaned_data['username']
        
        # Lógica para autenticar por EMAIL ou USERNAME (Fallback)
        try:
            user = User.objects.get(email=username)
        except User.DoesNotExist:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                # Se não encontrar por nenhum dos dois, levanta o erro
                raise forms.ValidationError("Nenhuma conta encontrada com este e-mail ou nome de usuário.")
        
        return user.username