app_name = "gymos"
app_title = "GymOS"
app_publisher = "Rohit Kumar Soni"
app_description = "Multi-branch Gym Management SaaS"
app_email = "admin@example.com"
app_license = "GPL-3.0"
required_apps = ["erpnext"]

fixtures = [
    {"dt": "Role", "filters": [["name", "in", [
        "GymOS Manager", "GymOS Receptionist", "GymOS Trainer", "GymOS Member", "GymOS Device"
    ]]]}
]

scheduler_events = {
    "hourly": ["gymos.tasks.process_expiry_notifications"],
    "daily": [
        "gymos.tasks.update_membership_statuses",
        "gymos.tasks.queue_renewal_reminders",
    ],
}

permission_query_conditions = {
    "Gym Member": "gymos.permissions.branch_condition",
    "Gym Membership": "gymos.permissions.branch_condition",
    "Gym Check In": "gymos.permissions.branch_condition",
}

has_permission = {
    "Gym Member": "gymos.permissions.has_branch_permission",
    "Gym Membership": "gymos.permissions.has_branch_permission",
    "Gym Check In": "gymos.permissions.has_branch_permission",
}
