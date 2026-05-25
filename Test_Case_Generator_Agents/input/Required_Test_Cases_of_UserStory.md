Created by Veronika Krasilia, last updated on Apr 16, 2026  2 minute read
Epic	User Profile Management
US name	Automatic Role Assignment
Role	Admin
Description	As an Admin, I want the application to automatically assign roles to new users based on predefined criteria so that users can have appropriate access and permissions.
Acceptance Criteria:
There are three roles in the application: Customer, Travel Agent, and Admin.
The list of users with the "Travel Agent" role should be manually created/added in the database by an Admin or application developers.
When a new user registers, the system must verify if their email is listed in the pre-defined "Travel Agent" list.
If the user's email is in the "Travel Agent" list, the system must automatically assign them the "Travel Agent" role (the same logic applies to the Admin role, though Admin assignment is out of scope for Sprint 1).
Users whose emails are not listed in the "Travel Agent" list are automatically assigned the "Customer" role upon account creation.
For users logged in as a Travel Agent or Admin, the role should be correctly displayed near the user profile icon.
The assignment of the role to new users occurs automatically, without any manual intervention by an admin