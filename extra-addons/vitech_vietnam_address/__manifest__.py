# -*- coding: utf-8 -*-
{
  'name': "Vitech Vietnam Address",
  'version': '1.0',
  'sequence': 1,
  'summary': 'List Vietnam Addresses',
  'author': "Vitech",
  'website': "https://www.vitechgroup.vn",

  # Categories can be used to filter modules in modules listing
  # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
  # for the full list
  'category': 'Portal',

  # any module necessary for this one to work correctly
  'depends': ['base'],

  # always loaded
  'data': [
    'security/ir.model.access.csv',
    'data/vitech.vietnam.regions.csv',
    'data/vitech.vietnam.provinces.csv',
    'data/vitech.vietnam.districts.csv',
    'data/vitech.vietnam.wards.csv'
  ],
  # only loaded in demonstration mode
  'demo': [

  ],
  'license': 'LGPL-3',
  'auto_install': True
}
