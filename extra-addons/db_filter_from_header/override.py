from odoo import http

_old_get_session_and_dbname = http.Request._get_session_and_dbname


def _new_get_session_and_dbname(self):
  session, dbname = _old_get_session_and_dbname(self)
  if not dbname:
    dbname = (self.httprequest.headers.get('x-db'))
  return session, dbname


http.Request._get_session_and_dbname = _new_get_session_and_dbname
