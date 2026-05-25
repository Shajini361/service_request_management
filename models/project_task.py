from odoo import models, fields
from odoo.exceptions import ValidationError


class ProjectTask(models.Model):
    _inherit = 'project.task'

    service_request_id = fields.Many2one(
        'service.request',
        string="Service Request"
    )


class ServiceRequest(models.Model):
    _inherit = 'service.request'

    # =====================================
    # TASK RELATION
    # =====================================

    task_ids = fields.One2many(
        'project.task',
        'service_request_id',
        string="Tasks"
    )

    task_count = fields.Integer(
        string="Task Count",
        compute="_compute_task_count"
    )

    # =====================================
    # COMPUTE TASK COUNT
    # =====================================

    def _compute_task_count(self):

        for rec in self:
            rec.task_count = len(rec.task_ids)

    # =====================================
    # CREATE PROJECT TASK
    # =====================================

    def action_create_task(self):

        for rec in self:

            if rec.task_ids:
                raise ValidationError(
                    "Project Task already created."
                )

            task = self.env['project.task'].create({

                'name': rec.reference,

                'description': rec.description,

                'user_ids': [(6, 0, [rec.assigned_user.id])]
                if rec.assigned_user else False,

                'service_request_id': rec.id,

            })

            return {
                'type': 'ir.actions.act_window',
                'name': 'Project Task',
                'res_model': 'project.task',
                'res_id': task.id,
                'view_mode': 'form',
                'target': 'current',
            }

    # =====================================
    # SMART BUTTON
    # =====================================

    def action_view_tasks(self):

        self.ensure_one()

        return {
            'type': 'ir.actions.act_window',
            'name': 'Tasks',
            'res_model': 'project.task',
            'view_mode': 'tree,form',
            'domain': [('service_request_id', '=', self.id)],
            'target': 'current',
        }