from datetime import timedelta

from odoo import models, fields


class ServiceRequest(models.Model):
    _inherit = 'service.request'

    # =====================================
    # CRON JOB
    # =====================================

    def cron_pending_request_reminder(self):

        pending_requests = self.search([
            ('state', '=', 'submitted'),
            ('request_date', '<=',
             fields.Date.today() - timedelta(days=3))
        ])

        manager_group = self.env.ref(
            'service_request_management.group_manager'
        )

        for rec in pending_requests:

            for manager in manager_group.users:

                rec.activity_schedule(
                    'mail.mail_activity_data_todo',
                    summary='Pending Approval Reminder',
                    note='This request is pending approval for more than 3 days.',
                    user_id=manager.id
                )