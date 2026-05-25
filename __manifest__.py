{
    'name': 'Service Request Management',
    'version': '1.0.0',
    'summary': 'Service Request Workflow System (Approval Process)',

    'description': """
Service Request Management System

Features:
- Create service requests
- Submit / Approve / Reject workflow
- Automatic sequence (SR00001)
- Chatter (mail tracking)
- Role-based security
    """,

    'category': 'Operations',
    'author': 'Your Name',
    'website': 'https://www.example.com',

    'depends': [
        'base',
        'mail',
        'project'   # 👈 added (for task integration future)
    ],

    'data': [
        # SEQUENCE FIRST (IMPORTANT)
        'data/sequence.xml',
        'data/cron.xml',

        # SECURITY
        'security/security.xml',
        'security/ir.model.access.csv',
        'security/rules.xml',

        # VIEWS
        'views/service_request_view.xml',
        'views/project_task_view.xml',
    ],

    'application': True,
    'installable': True,
    'license': 'LGPL-3',
}