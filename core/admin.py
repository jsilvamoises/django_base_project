# core/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import Exemplo, Categoria, Perfil

# Ações personalizadas
@admin.action(description='Marcar como publicado')
def marcar_publicado(modeladmin, request, queryset):
    queryset.update(status='publicado')

@admin.action(description='Marcar como rascunho')
def marcar_rascunho(modeladmin, request, queryset):
    queryset.update(status='rascunho')

class PerfilInline(admin.StackedInline):
    model = Perfil
    can_delete = False
    verbose_name_plural = 'Perfil'
    fieldsets = (
        ('Informações do Perfil', {
            'fields': ('bio', 'telefone', 'data_nascimento')
        }),
    )

class UserAdminCustomizado(UserAdmin):
    inlines = [PerfilInline]
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_perfil_telefone')
    
    def get_perfil_telefone(self, obj):
        if hasattr(obj, 'perfil_exemplo'):
            return obj.perfil_exemplo.telefone
        return '-'
    get_perfil_telefone.short_description = 'Telefone'

# Desregistra o UserAdmin padrão e registra o customizado
admin.site.unregister(User)
admin.site.register(User, UserAdminCustomizado)

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ativo', 'criado_em')
    list_filter = ('ativo',)
    search_fields = ('nome',)
    list_editable = ('ativo',)

@admin.register(Exemplo)
class ExemploAdmin(admin.ModelAdmin):
    # Configurações de lista
    list_display = ('titulo', 'categoria', 'status', 'ativo', 'destaque', 'preco', 'quantidade', 'criado_em', 'visualizar_imagem')
    list_filter = ('status', 'ativo', 'destaque', 'categoria', 'criado_em')
    search_fields = ('titulo', 'slug', 'descricao', 'email_contato')
    list_editable = ('status', 'ativo', 'destaque')
    list_per_page = 25
    date_hierarchy = 'criado_em'
    ordering = ('-criado_em',)
    
    # Ações personalizadas
    actions = [marcar_publicado, marcar_rascunho]
    
    # Campos de relacionamento com autocomplete
    autocomplete_fields = ('categoria', 'autores')
    
    # Campos somente leitura
    readonly_fields = ('criado_em', 'atualizado_em', 'visualizar_imagem_admin')
    
    # Organização dos campos no formulário
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('titulo', 'slug', 'descricao', 'status')
        }),
        ('Detalhes', {
            'fields': ('categoria', 'autores', 'perfil'),
            'classes': ('collapse',)  # colapsável
        }),
        ('Valores', {
            'fields': ('quantidade', 'preco', 'peso', 'avaliacao')
        }),
        ('Datas', {
            'fields': ('data_inicio', 'data_fim', 'duracao')
        }),
        ('Contato e Links', {
            'fields': ('email_contato', 'site')
        }),
        ('Arquivos e Mídia', {
            'fields': ('arquivo', 'imagem', 'visualizar_imagem_admin')
        }),
        ('Configurações', {
            'fields': ('ativo', 'destaque')
        }),
        ('Metadados', {
            'fields': ('metadados',)
        }),
        ('Auditoria', {
            'fields': ('criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        }),
    )
    
    # Método para exibir uma miniatura da imagem na lista
    def visualizar_imagem(self, obj):
        if obj.imagem:
            return format_html('<img src="{}" width="50" height="50" style="object-fit:cover;" />', obj.imagem.url)
        return '-'
    visualizar_imagem.short_description = 'Imagem'
    
    # Método para exibir imagem no formulário de edição
    def visualizar_imagem_admin(self, obj):
        if obj.imagem:
            return format_html('<img src="{}" width="100" height="100" style="object-fit:cover;" />', obj.imagem.url)
        return 'Nenhuma imagem'
    visualizar_imagem_admin.short_description = 'Pré-visualização da Imagem'
    
    # Personalização do formulário
    radio_fields = {'status': admin.HORIZONTAL}  # status como radio buttons
    
    # Suporte a filtros customizados (exemplo simples)
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('categoria', 'perfil').prefetch_related('autores')