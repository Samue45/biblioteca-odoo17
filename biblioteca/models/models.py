from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class BibliotecaLibro(models.Model):
    _name = 'biblioteca.libro'
    _description = 'Libro de Biblioteca'

    # CAMPOS ORIGINALES
    name = fields.Char(string='Título', required=True)
    author = fields.Char(string='Autor')
    pages = fields.Integer(string='Número de páginas')
    publish_date = fields.Date(string='Fecha publicación')
    available = fields.Boolean(string='Disponible', default=True)

    # 🚀 NUEVOS CAMPOS
    isbn = fields.Char(string='ISBN', size=13)
    category = fields.Selection([
        ('ficcion', 'Ficción'),
        ('no_ficcion', 'No ficción'),
        ('clasico', 'Clásico'),
        ('infantil', 'Infantil'),
    ], string='Categoría', default='ficcion')
    price = fields.Float(string='Precio (€)', default=0.0)
    borrow_count = fields.Integer(string='Préstamos totales', default=0)
    last_borrow_date = fields.Date(string='Último préstamo')
    
    # 🚀 CAMPO COMPUTADO (nuevo)
    status = fields.Selection([
        ('disponible', 'Disponible'),
        ('prestado', 'Prestado'),
        ('popular', 'Popular'),
    ], string='Estado', compute='_compute_status', store=True)

    # 🚀 VALIDACIONES
    @api.constrains('isbn')
    def _check_isbn(self):
        for record in self:
            if record.isbn and len(record.isbn.replace('-', '').replace(' ', '')) != 13:
                raise ValidationError(_('El ISBN debe tener exactamente 13 dígitos (sin guiones ni espacios)'))

    @api.constrains('pages')
    def _check_pages(self):
        for record in self:
            if record.pages <= 0:
                raise ValidationError(_('El número de páginas debe ser mayor que 0'))

    # 🚀 CAMPO COMPUTADO
    @api.depends('borrow_count', 'available')
    def _compute_status(self):
        for record in self:
            if record.borrow_count > 10:
                record.status = 'popular'
            elif record.available:
                record.status = 'disponible'
            else:
                record.status = 'prestado'

    # 🚀 PROCESOS AUTOMÁTICOS
    @api.model
    def create(self, vals):
        if 'available' not in vals:
            vals['available'] = True
        record = super(BibliotecaLibro, self).create(vals)
        return record

    def write(self, vals):
        res = super(BibliotecaLibro, self).write(vals)
        # Si cambian a disponible, resetear contador préstamos
        if 'available' in vals and vals['available']:
            self.write({'borrow_count': 0, 'last_borrow_date': False})
        return res

