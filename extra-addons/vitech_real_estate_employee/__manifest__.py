# -*- coding: utf-8 -*-
{
    'name': "Vitech Real Estate Employee",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','web', 'vitech_real_estate_core'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'security/real_estate_employee_security.xml',
        'views/real_estate_employee.xml',
        'views/real_estate_menu.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
'assets': {
        'web.assets_backend': [
            'vitech_real_estate_employee/static/src/**/*.js',
            'vitech_real_estate_employee/static/src/**/*.xml',
            'vitech_real_estate_employee/static/src/**/*.scss',
        ],
    },
    'post_init_hook': 'post_init_hook',
    # 'assets': {
    #     'web.assets_backend': [
    #         'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css',
    #         'vitech_real_estate_employee/static/src/**/*.js',
    #         'vitech_real_estate_employee/static/src/**/*.xml',
    #         'vitech_real_estate_employee/static/src/**/*.scss',
    #     ],
    # },
}
