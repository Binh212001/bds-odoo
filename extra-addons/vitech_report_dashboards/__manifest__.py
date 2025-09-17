# -*- coding: utf-8 -*-
{
    'name': "Vitech Report Dashboard",

    'summary': """
        Short (1 phrase/line) """,
    'sequence': -1,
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
    'depends': ['base', 'web','vitech_bds_project','vitech_bds_contact','vitech_real_estate_employee'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
          'vitech_report_dashboards/static/src/**/*.js',
          'vitech_report_dashboards/static/src/**/*.xml',
          'vitech_report_dashboards/static/src/**/*.scss',
        ],
    },
}
