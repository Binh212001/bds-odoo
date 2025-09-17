# -*- coding: utf-8 -*-

from . import controllers
from . import models

from odoo import api, SUPERUSER_ID


def _populate_delegate_records(env):
  env['res.users'].sudo().create_delegate_records()


def post_init_hook(env):
  _populate_delegate_records(env)
