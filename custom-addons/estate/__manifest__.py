{
    'name': 'Real Estate',
    'version': '0.0.0.16',
    'summary': 'Real Estate Management',
    'description': 'Real Estate Management System for Odoo 16 with features like property listings, client management, and sales tracking.',
    'category': 'Real Estate',
    'author': 'Abdelhameed Mohamed',
    'website': 'https://www.odoo.com',
    'depends': ['base', 'mail', 'contacts'],
    'data': [
        'security/ir.model.access.csv',
        'data/estate_property_type_date.xml',
        'views/estate_property_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/estate_property_offer_views.xml',
        'views/res_users_inherit_views.xml',
        'views/estate_menus.xml',
    ],
    'demo': [
        'demo/estate_demo.xml',
        'demo/estate_property_type_demo.xml',
    ],
    'assets': {
        
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
}