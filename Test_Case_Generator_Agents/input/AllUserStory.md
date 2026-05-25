FUll USer Story:
Let me share the detailed User story then you should continue to generate:
We use abbreviations for different roles to make communication clearer:

US (User Story): This represents a feature or requirement from the viewpoint of a user or system manager. It describes what the feature does and why it is valuable.

TA (Travel Agent): This role involves features related to managing travel bookings and customer interactions, like creating custom itineraries, and providing travel recommendations to customers.

C (Customer): This role involves features related to searching and booking travel packages, managing personal travel itineraries, and accessing travel-related information and recommendations, all while interacting with travel agents and receiving personalized support throughout the travel planning process.

A (Admin): The Admin role focuses on the system's backend operations needed for running the Travel Agency efficiently. This includes tasks like managing the 'TA operations report', tracking customers bookings, and setting up the system for smooth operations.





US_1_User Profile Registration (R23)
US_2_User Login (R23)
US_3_Automatic Role Assignment (R23)
US_4_Select Available Tours (R23)
US_5_View detailed information on selected tour (R23)
US_6_Tour booking by Customer (R23)
US_7_Documents uploading by Customer (R23) (Optional)
US_8_Tour booking Management by Travel Agent (R23)
US_9_Customer's feedback (R23)
US_10_Automated reports (R23)
US_11_Reporting Interface (R23) (Optional)
US_12_Update Profile information (R23) (Optional)
US_13_User Password Recovery (R23) (Optional)
US_14_CAPTCHA during the registration process (R23)
US_15_Admin_Dashboard (R23) (Optional)
US_16_Social Media Logins (e.g., Google, Facebook, etc.) (R23) (Optional)
US_17_Secure User Profile Registration (R23) (Optional)
US_AI_01 Automated Feedback Moderation by AI (R23)
US_AI_02 Automated Staff & Business Activity Analysis by AI (R23)


US_1_User Profile Registration (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	User Profile Management
US name	User Profile Registration
Role	Customer
Description	As a Customer user I want to create a profile so that I can access the travel agency application and start planning my trips.
Acceptance Criteria:
The registration form should contain the following fields:
First name
Last name
Email
Create password
Confirm password
The application should validate the input fields (e.g., email format, password strength).
The application should check for the uniqueness of the email.
The user should get a confirmation message upon successful registration and be redirected to the "Sign in" page.
Best Practices

Password security guidelines follow NIST SP 800-63B standards.

Implementation best practices based on OWASP Authentication Cheat Sheet.


US_1_User Profile Registration (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	User Profile Management
US name	User Profile Registration
Role	Customer
Description	As a Customer user I want to create a profile so that I can access the travel agency application and start planning my trips.
Acceptance Criteria:
The registration form should contain the following fields:
First name
Last name
Email
Create password
Confirm password
The application should validate the input fields (e.g., email format, password strength).
The application should check for the uniqueness of the email.
The user should get a confirmation message upon successful registration and be redirected to the "Sign in" page.
Best Practices

Password security guidelines follow NIST SP 800-63B standards.

Implementation best practices based on OWASP Authentication Cheat Sheet.

US_3_Automatic Role Assignment (R23)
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
The assignment of the role to new users occurs automatically, without any manual intervention by an admin.
Best Practices

Ensure role-based access control (RBAC) is strictly enforced at the API level (Spring Security), not just hidden on the frontend.

The pre-defined list of privileged emails (Travel Agents/Admins) should be securely managed and accessed by the backend application.


US_4_Select Available Tours (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	Travel booking management
US name	Select Available Tours
Role	Customer
Description	As a Customer (registered or not), I want to select available tours so that I can explore, compare travel options, and make trip decisions.
Acceptance Criteria:
Selection options for Tours are accessible from the Main page.
The user is able to filter Tours by:
Destination (country/city)
Tour start date and Days in tour (7 days, 10 days, 12 days)
Meal plan
Quantity of guests
Resort type
The Tour information is presented in a clear format, showing the destination, hotel star rating, tour start date, and end date.
The application shows only tours available for booking. If a tour package is fully booked, it should not appear in the search results.


US_5_View detailed information on selected tour (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	Travel Booking management
US name	View detailed information on selected tour
Role	Customer
Description	As a Customer (registered or not), I want to see detailed information on the tour I chose so that I can make an informed decision about my journey.
Acceptance Criteria:
The Customer is able to see detailed information for any selected tour by clicking on its package tile.
Each tour card should include key details such as:
Tour dates
Hotel name
Hotel description
Price of the tour per person (for 7 days, 10 days, 12 days)
Meal plan (All inclusive, Breakfast, Full board, Half Board)
Customer Reviews/Ratings
"Book the tour" action button
The Customer should be able to change the tour start date and quantity of days directly from the tour description page before booking.
The Customer should be able to change the number of tourists directly from the tour description page before booking.
The Customer should be able to change the meal plan options directly from the tour description page before booking.

US_6_Tour booking by Customer (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  2 minute read
Epic	Travel Booking management
US name	Tour booking by Customer
Role	Customer
Description	As a Customer, I want to be able to book Tours through the travel agency's application so that I can easily plan and secure my travel details in one place.
Acceptance Criteria:
The Customer can access the Tour booking form from the Main page by using selection options and choosing available Tours, or they can book the package directly from the Tour detailed information card.
If a non-logged-in Customer tries to access the Tour booking form, the application should not display the form and must prompt the user to log in or sign up.
The reservation form must indicate the destination, hotel name and star rating, quantity of guests, tour start date, and quantity of days.
The application must prevent overbooking by ensuring that no booking can be made for a tour with fully-booked capacity.
After submitting the Tour booking form, the Customer must receive a confirmation message indicating the booking was made successfully.
The travel agent's contact data is automatically included in the booking, as each travel agent is assigned to a specific tour.
The tourists' passports and payment confirmation documents are uploaded to the booking or sent to the email of the Travel Agent responsible for the booking (Optional).
The booked Tour is accessible for management from the Customer dashboard.
The Customer can cancel a booked Tour if, for some reason, they cannot attend.
Cancellation of the Tour without any fees is possible no later than 10 days before the actual tour start date.
The booked Tours should be stored securely and accessible only to the Customer and the assigned Travel Agent.
The system should automatically update the status of a Tour to "Finished" once the tour end date has been reached.

US_7_Documents uploading by Customer (R23) (Optional)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	Tour Booking management
US name	Tour booking Management by Customer
Role	Customer
Description	As a Customer, I want to be able to upload passports and confirmations to my booking so that the Travel agent can check and confirm the documents on time.
Acceptance Criteria:
The booked Tour is accessible for management from the Customer dashboard.
At the booked Tour tile, a Customer can see the "Upload documents" button.
Depending on the quantity of guests, the "Upload documents" form is opened with the corresponding prerequisite parameters.
In the modal window shown after clicking the "Upload documents" button, the Customer can upload passports for all tourists listed on the booking, as well as payment confirmations.


US_8_Tour booking Management by Travel Agent (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	Tour Booking management
US name	Tour booking Management by Travel Agent
Role	Travel Agent
Description	As a Travel Agent, I want to manage Customer bookings, including changing dates and canceling reservations, so I can provide personalized support to my Customers.
Acceptance Criteria:
The Tour booking Management interface should be accessible from the Travel Agent dashboard.
The Travel Agent's contact data is automatically included in the booking, as each Travel Agent is assigned to a specific tour.
The Travel Agent should check and confirm all documents provided by the Customer and, after approval, mark the booking as "Confirmed".
Once a tour is "Confirmed" by the Travel Agent, no further changes to the quantity of guests or the meal plan can be made; only cancellation remains possible.
The application should automatically update the status of a Tour to "Finished" once the tour end date has been reached.
The Travel Agent can cancel a scheduled Tour if there is a significant reason (e.g., Customer or hotel emergency).
Cancellation of the Tour without any fees is possible no later than 10 days before the actual tour start date.
The booked Tours should be stored securely and accessible only to the Customer and the assigned Travel Agent.
The Travel Agent should have the ability to edit Tours assigned to them (quantity of tourists, meal plan, days in tour) with confirmation from the Customer. Confirmation can be handled:
Offline (in person or by phone).
Inside the application via a change request (Optional).

US_9_Customer's feedback (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	Tour Booking management
US name	Customer's feedback
Role	Customer
Description	As a Customer, I want to be able to use the feedback option so that I can provide feedback for my travel experience.
Acceptance Criteria:
When a tour is marked as "Started," the Customer can provide feedback evaluating the travel experience.
A "Star" rating is mandatory for all feedback. A textual comment is mandatory for ratings of 1–3 stars and optional for ratings of 4–5 stars.
Once feedback is submitted, the Customer has the option to update or view it within their "Finished" booking.
After submission, the feedback should be clearly displayed on the Tour detailed information page.
Best Practices

Implement automated moderation or sentiment analysis for textual comments to flag inappropriate content before it appears on the tour page.
Ensure feedback updates are processed as individual application events to maintain data consistency in the database.

Created by Veronika Krasilia, last updated on Apr 17, 2026  2 minute read
Epic	Reporting System
US name	Automated reports
Role	Admin
Description	As an Admin, I want to receive automated reports containing statistics for each Travel agent and Tour so that I can monitor and evaluate performance effectively.
Acceptance Criteria (Backend Scope):
Data Capture: The system must automatically capture and store tour booking data for each Travel Agent, triggered by tour state change events within the application.
Data Storage: Tour statistics must be stored securely in the database, structured to support efficient retrieval and aggregation for reporting purposes.
Report Generation: The reporting component of the backend application must compile tour booking statistics into a report format, aggregating data such as sales statistics, revenue, and client satisfaction.
Scheduling: The application must be configured to trigger the report generation process on a weekly basis.
Email Distribution: The compiled reports must be sent to the Travel Agency Head's email using the integrated email distribution service, ensuring reliability and timeliness.
Data Integrity and Security: All processes from data capture to email distribution must maintain high levels of data integrity and comply with security standards.
Report format: Reports should be sent in an editable file format (Excel, CSV, etc.).
Best Practices

Use Spring Boot Scheduling or Kubernetes CronJobs for reliable weekly report triggers.

Implement asynchronous processing for report generation to avoid blocking core application performance.

Follow SOLID principles to separate data aggregation logic from the email delivery service.

Revenue Placeholder: Use a test value of $1,000 per person per week for reporting logic. The team may adjust this mock price as needed for development.

Report Templates:
1. Travel agent performance:
Lola Diaz	LolaDiaz@sparkl.com	15.01.2025	22.01.2025	130	+10%	4,5	3	+5%	246 500	+5%
Diana Rossi	DiRossi@sparkl.com	15.01.2025	22.01.2025	128	-4%	3,7	2	-10%	229 120	-3%
Mark Fisher	MarkFisher@sparkl.com	15.01.2025	22.01.2025	138	+15%	4,7	3	+10%	267 820	+10%
2. Sales statistics report:
Tropical Caribe	Dominican Republic	Punta Cana	15.01.2025	22.01.2025	254	+9%	4,8	3	+5%	472 650	+5%
Garden Resort & SPA	Dominican Republic	Punta Cana	15.01.2025	22.01.2025	179	-2%	3,9	2	-10%	335 730	-3%
Haven Island	Dominican Republic	Barahona	15.01.2025	22.01.2025	154	-6%	4,3	3	-5%	298 760	-10%


US_11_Reporting Interface (R23) (Optional)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	Tour Booking management
US name	Feedback Moderation by Admin
Role	Admin
Description	As an Admin, I want to be able to moderate customer feedback so that I can ensure the quality and appropriateness of content displayed on the tour pages.
Acceptance Criteria:
The Admin can access the Feedback Moderation panel from the Admin Dashboard.
The interface must display a list of all submitted feedback, including the customer name, tour name, rating (stars), and textual comment.
The Admin should have the ability to change the visibility status of any feedback (e.g., "Published" or "Hidden").
Feedback marked as "Hidden" must be immediately removed from the public Tour detailed information page.
The Admin can filter feedback by rating (e.g., show only 1-star reviews) or by tour category to identify areas for service improvement.
The application logic should automatically flag feedback containing prohibited keywords for manual review by the Admin.
Best Practices

Use Spring Data MongoDB for efficient filtering and status updates of large volumes of feedback data.

Implement caching (e.g., Redis) for published feedback to ensure high performance when customers view tour details.

Ensure the moderation actions are logged in the system for audit purposes within the Kubernetes environment.

US_12_Update Profile information (R23) (Optional)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	User Profile Management
US name	Update Profile Information
Role	Customer, Travel Agent, Admin
Description	As a user, I want to update my profile information so that my details remain current and accurate.
Acceptance Criteria:
The profile update form is accessible from the user’s dashboard.
Users can navigate to the profile section and edit the following fields:
First name
Last name
E-mail
Photo (optional)
Password
The e-mail change functionality is located in a separate section of the Profile.
When changing an e-mail, the system must send a verification message to the new address containing a secure confirmation link or verification code.
The e-mail address is only updated in the user profile after successful verification (clicking the link or entering the code).
Each field has appropriate validation (e.g., e-mail format, required fields).
Upon successful submission, the user receives a confirmation message (HTTP 200 OK response).
If a submission error occurs, the user receives a message detailing the specific issue.
Sensitive data, such as passwords, must be handled securely (encrypted/hashed) by the backend application.
Best Practices

Implement Rate Limiting on profile updates and e-mail verification requests to prevent abuse.

Use Atomic Operations in the database to ensure that e-mail updates only persist after successful token validation.

Ensure that password updates require the user to enter their current password for additional security.


US_13_User Password Recovery (R23) (Optional)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	User Profile Management
US name	User Password Recovery
Role	Customer, Travel Agent, Admin
Description	As a Customer/Travel Agent/ Admin, I want to be able to recover my password in case I forgot it so that I can access my account smoothly and continue using the travel agency application.
Acceptance Criteria:
A "Forgot Password?" link or button must be available on the login page and easily accessible to users.
The application must require the user to provide their registered email address to initiate the password recovery process.
Users must receive a secure verification code sent to their registered email.
The verification code must expire after a predefined period (e.g., 15–30 minutes) to ensure security.
The user must be able to provide a new password that meets complexity requirements.
Upon successful password reset, users must receive a confirmation notification and be redirected to the "Sign in" page.
Best Practices

To prevent account enumeration, the application should return a generic success message (e.g., "If this email exists, a code has been sent") even if the email is not in the database.

Password security guidelines follow NIST SP 800-63B standards.

Passwords must be hashed using strong algorithms like BCrypt or Argon2 before being stored in the database.


US_14_CAPTCHA during the registration process (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	User Profile Management
US name	User Profile Registration (CAPTCHA)
Role	Customer, Travel Agent, Admin
Description	As a user, I want to complete a CAPTCHA during the registration process so that automated bot registrations are prevented and the platform remains secure.
Acceptance Criteria:
The registration form must display a CAPTCHA component below the standard user input fields.
The CAPTCHA functionality should support standard verification challenges (e.g., checkbox verification or image recognition).
Users who fail the CAPTCHA validation must receive a clear error message and be prompted to retry.
The CAPTCHA must be dynamic for each registration attempt to ensure answers cannot be reused.
The application must block the registration process unless the CAPTCHA is successfully validated.
Upon successful CAPTCHA validation, the application should proceed with the standard account creation workflow.
Best Practices

Implementation should follow OWASP Credential Stuffing Prevention guidelines.

Ensure the CAPTCHA is accessible (e.g., providing audio alternatives) to comply with WCAG 2.1 standards.

The backend application should verify the CAPTCHA token server-side before persisting any user data to the database.



Created by Veronika Krasilia, last updated on Apr 16, 2026  2 minute read
Epic	User Profile Management
US name	Admin Dashboard creation
Role	Admin
Description	As an Admin, I want to have a configuration dashboard that allows me to update employee lists so that I can efficiently manage user roles and information.
Acceptance Criteria:
The Admin must be able to access a configuration dashboard with a tab-based interface including:
Travel Agents List
Admins List
Reports
Management of e-mail lists affects only new user registrations. Changes do not impact existing accounts.
The Travel Agents List page must display:
Name of Travel Agent
E-mail address
Last login date
Date added to the system
Status (Active, Blocked, Invited, Archived)
Action buttons: Block, Activate, Archive, Add Travel Agent
Toggle: Show Archived Users
The Admin can perform the following actions on the Travel Agents list:
Add a new Travel Agent e-mail
Block or Activate a profile
Archive a profile
Toggle visibility of archived users
The Admins List page must display:
Name of Admin
E-mail address
Last login date
Date added to the system
Status (Active, Blocked, Invited)
Action buttons: Block, Activate, Archive, Add Admin
Toggle: Show Archived Users
The Admin can perform the following actions on the Admin list:
Add a new Admin e-mail
Block, Activate, or Archive profiles
Toggle visibility of archived users
Validation rules must be in place for all input fields (e.g., correct e-mail format, no empty fields) with clear error messages.
Any list updates (add, update, delete) must trigger a success or failure confirmation message (e.g., "Travel Agent list updated successfully").


Best Practices

Ensure all dashboard data is retrieved through a secure REST API from the application's primary database.
The system should use RBAC (Role-Based Access Control) implemented in Spring Security to restrict dashboard access to Admins only.
Implement pagination for user lists to maintain performance as the employee database grows


US_16_Social Media Logins (e.g., Google, Facebook, etc.) (R23) (Optional)
Created by Veronika Krasilia, last updated on Apr 16, 2026  2 minute read
Epic	User Profile Management
US name	Social Media Login
Role	Customer, Travel Agent, Admin
Description	As a user, I want to log into the system using my social media accounts (e.g., Google, Facebook, etc.) so that I can access the application quickly without remembering another password.
Acceptance Criteria:
The system must display social login options (e.g., "Login with Google", "Login with Facebook") on the login page.
Social login buttons must be visible and accessible on both desktop and mobile views.
When a user selects a social login option, the system must redirect them to the selected provider's authentication screen.
Users must provide their credentials directly on the provider's screen (no credentials stored locally for this process).
Upon successful authentication, the system must automatically log the user into their account.
A consent statement must be displayed before accessing data from the provider (e.g., retrieving name and email).
For first–time social logins, the system must:
Automatically associate the social account with an existing system account if the email addresses match.
Prompt the user to create a new account or link an existing one if no match is found.
If authentication fails (e.g., invalid credentials or service downtime), the system must display a clear error message.
Best Practices

Implement OAuth2 / OpenID Connect (OIDC) protocols using Spring Security for secure third–party authentication.
Ensure that JWT tokens generated after social login are handled securely and stored according to industry standards.
Monitor the status of social providers to ensure high availability of the login service.

US_17_Secure User Profile Registration (R23) (Optional)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	User Profile Management
US name	User Profile Registration (Secure)
Role	Customer
Description	As a Customer user I want to create a profile securely so that I can access the travel agency application and start planning my trips.
Acceptance Criteria:
The registration form must initially contain the following fields:
First name
Last name
E-mail
The system must verify the uniqueness of the e-mail address.
The system must send a secure verification code to the provided e-mail address.
The verification code must expire after a predefined period (15–30 minutes).
The e-mail address is verified once the user enters the correct code in the designated field.
Upon successful e-mail confirmation, the user is redirected to a page to set their credentials:
Password
Confirm password
The system must validate all input fields (e.g., e-mail format, password complexity).
Upon successful registration, the user receives a confirmation message and is redirected to the "Sign in" page.
Best Practices

Password security guidelines follow NIST SP 800-63B standards.

Implementation best practices based on OWASP Authentication Cheat Sheet.

Use Spring Security for credential validation and secure session management within the Kubernetes cluster.


US_AI_01 Automated Feedback Moderation by AI (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	Customer Feedback Management
US name	Automated Feedback Moderation
Role	Admin
Description	As an Admin, I want customers' feedback to be automatically moderated using an external AI model so that inappropriate or harmful content is detected and flagged before publication.
Acceptance Criteria:
The application allows users to submit feedback through the designated UI.
Upon submission, the feedback is automatically sent to an external AI moderation service for analysis.
The application must use secure authentication (e.g., API keys stored in environment variables or secrets) to communicate with the AI provider.
The moderation results (e.g., Approved, Flagged, or Needs Edit) must be processed by the application logic.
If the feedback is flagged as inappropriate, the user must be notified and prevented from publishing the content.
The system must handle errors gracefully (e.g., service downtime or network timeouts) and provide clear information to the user.
Responsible AI principles must be followed to ensure the moderation process is fair and transparent.
Best Practices and Integration

Use the Azure OpenAI SDK to integrate with the EPAM DIAL platform.
Follow the Responsible AI Principles to minimize bias in automated moderation.
Refer to the internal guide on how to embed AI into the app for configuration details.
Implement a fallback mechanism (e.g., manual moderation queue) in case the AI service is unavailable.

US_AI_02 Automated Staff & Business Activity Analysis by AI (R23)
Created by Veronika Krasilia, last updated on Apr 16, 2026  1 minute read
Epic	Reporting System
US name	Automated Staff and Business Analysis
Role	Admin
Description	As an Admin, I want AI to analyze staff and business activity reports so I can easily identify key trends and potential issues.
Acceptance Criteria:
The application provides an interface for Admins to upload or select staff and business activity reports.
Upon submission, report data is sent to an LLM deployed on EPAM DIAL via the Azure OpenAI SDK.
The application uses securely stored API keys for authentication.
The AI model returns a summary highlighting key trends, anomalies, and potential issues found in the data.
Admins receive clear, actionable insights and visualizations based on the AI analysis results.
The system handles errors gracefully (e.g., service timeouts or connectivity issues) and provides clear feedback to the Admin.
Documentation for SDK configuration and API management is available.
Best Practices and Integration

Integrate with EPAM DIAL using the official Azure OpenAI SDK for consistent communication.
Refer to the internal guide: embed AI into the app.
Use asynchronous processing for large report analyses to avoid UI freezing or timeouts.
Ensure data privacy: strip or mask PII (Personally Identifiable Information) before sending data to the LLM.