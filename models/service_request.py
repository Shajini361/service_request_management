from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError


class ServiceRequest(models.Model):
    _name = 'service.request'
    _description = 'Service Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    reference = fields.Char(
        string="Reference",
        default="New",
        readonly=True
    )

    customer = fields.Many2one(
        'res.partner',
        string="Customer",
        tracking=True
    )

    request_date = fields.Date(
        string="Request Date",
        default=fields.Date.context_today,
        tracking=True
    )

    assigned_user = fields.Many2one(
        'res.users',
        string="Assigned User"
    )

    priority = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High')
    ], string="Priority", tracking=True)

    estimated_cost = fields.Float(
        string="Estimated Cost"
    )

    description = fields.Text(
        string="Description"
    )

    approval_reason = fields.Text(
        string="Approval Reason"
    )

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string="Status",
        default='draft',
        tracking=True
    )

    active = fields.Boolean(default=True)

    # =====================================
    # PROJECT TASK
    # =====================================

    project_task_id = fields.Many2one(
        'project.task',
        string="Project Task",
        readonly=True
    )

    project_task_count = fields.Integer(
        string="Task Count",
        compute="_compute_project_task_count"
    )

    def _compute_project_task_count(self):
        for rec in self:
            rec.project_task_count = 1 if rec.project_task_id else 0

    def action_create_project_task(self):

        for rec in self:

            if rec.project_task_id:
                raise UserError("Project Task already created.")

            task = self.env['project.task'].create({
                'name': rec.reference,
                'description': rec.description or '',
                'user_ids': [(6, 0, [rec.assigned_user.id])] if rec.assigned_user else False,
                'partner_id': rec.customer.id if rec.customer else False,
            })

            rec.project_task_id = task.id

            rec.message_post(
                body="Project Task Created : %s" % task.name
            )

    def action_view_project_tasks(self):

        self.ensure_one()

        return {
            'type': 'ir.actions.act_window',
            'name': 'Project Task',
            'res_model': 'project.task',
            'view_mode': 'form',
            'res_id': self.project_task_id.id,
            'target': 'current',
        }

    # =====================================
    # WORKFLOW
    # =====================================

    def action_submit(self):

        for rec in self:

            # Estimated Cost Validation
            if rec.estimated_cost <= 0:
                raise ValidationError(
                    "Please enter Estimated Cost before submission."
                )

            rec.state = 'submitted'

        return True

    def action_approve(self):

        for rec in self:
            rec.state = 'approved'

        return True

    def action_reject(self):

        for rec in self:
            rec.state = 'rejected'

        return True

    def action_reset_to_draft(self):

        for rec in self:
            rec.state = 'draft'

        return True

    # =====================================
    # DELETE RESTRICTION
    # =====================================

    def unlink(self):

        for rec in self:

            if rec.state == 'approved':
                raise ValidationError(
                    "Approved requests cannot be deleted."
                )

        return super().unlink()

    # =====================================
    # SEQUENCE
    # =====================================

    @api.model
    def create(self, vals):

        if not vals.get('reference') or vals.get('reference') == 'New':

            vals['reference'] = self.env['ir.sequence'].next_by_code(
                'service.request.sequence'
            ) or 'SR00001'

        return super().create(vals)