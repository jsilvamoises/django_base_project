# core/models.py
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

class Categoria(models.Model):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ['nome']

    def __str__(self):
        return self.nome

class Exemplo(models.Model):
    # Escolhas para campo de seleção
    STATUS_CHOICES = [
        ('rascunho', 'Rascunho'),
        ('publicado', 'Publicado'),
        ('arquivado', 'Arquivado'),
    ]

    # Campos básicos
    titulo = models.CharField("Título", max_length=200, help_text="Título do exemplo")
    slug = models.SlugField("Slug", unique=True, help_text="Identificador único para URL")
    descricao = models.TextField("Descrição", blank=True)

    # Campos numéricos
    quantidade = models.IntegerField("Quantidade", default=0)
    preco = models.DecimalField("Preço", max_digits=10, decimal_places=2, blank=True, null=True)
    peso = models.FloatField("Peso (kg)", blank=True, null=True)
    avaliacao = models.PositiveSmallIntegerField(
        "Avaliação", 
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        blank=True, null=True
    )

    # Campos de data/hora
    data_inicio = models.DateField("Data de início", blank=True, null=True)
    data_fim = models.DateTimeField("Data e hora final", blank=True, null=True)
    duracao = models.TimeField("Duração", blank=True, null=True)
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)
    atualizado_em = models.DateTimeField("Atualizado em", auto_now=True)

    # Campos booleanos
    ativo = models.BooleanField("Ativo", default=True)
    destaque = models.BooleanField("Destaque", default=False)

    # Campos de e-mail, URL, etc.
    email_contato = models.EmailField("E-mail de contato", blank=True)
    site = models.URLField("Site", blank=True)

    # Campos de arquivo e imagem
    arquivo = models.FileField("Arquivo anexo", upload_to='exemplos/arquivos/', blank=True, null=True)
    imagem = models.ImageField("Imagem", upload_to='exemplos/imagens/', blank=True, null=True)

    # Campos de relação
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Categoria")
    autores = models.ManyToManyField(User, blank=True, verbose_name="Autores")
    perfil = models.OneToOneField('Perfil', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Perfil relacionado")

    # JSONField (Django 3.1+)
    metadados = models.JSONField("Metadados", default=dict, blank=True, help_text="Dados adicionais em JSON")

    # Status com escolhas
    status = models.CharField("Status", max_length=20, choices=STATUS_CHOICES, default='rascunho')

    class Meta:
        verbose_name = "Exemplo"
        verbose_name_plural = "Exemplos"
        ordering = ['-criado_em']

    def __str__(self):
        return self.titulo

class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil_exemplo')
    bio = models.TextField(blank=True)
    telefone = models.CharField(max_length=20, blank=True)
    data_nascimento = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"Perfil de {self.usuario.username}"