resource "google_monitoring_notification_channel" "budget_email" {
  display_name = "Budget alerts - personal email"
  type         = "email"

  # default_labels does not reach this field, so label it explicitly.
  user_labels = {
    app        = "feelings-atlas"
    env        = var.env
    managed-by = "terraform"
  }

  labels = {
    email_address = var.budget_alert_email
  }

  depends_on = [google_project_service.apis]
}

resource "google_billing_budget" "monthly" {
  billing_account = var.billing_account_id
  display_name    = "${var.project_id} monthly"

  # Only this project's spend counts; other projects on the same billing
  # account (the company's) never trigger these alerts.
  budget_filter {
    projects = ["projects/${google_project.this.number}"]
  }

  amount {
    specified_amount {
      currency_code = "INR"
      units         = tostring(var.budget_amount_inr)
    }
  }

  threshold_rules {
    threshold_percent = 0.5
  }
  threshold_rules {
    threshold_percent = 0.9
  }
  threshold_rules {
    threshold_percent = 1.0
  }
  threshold_rules {
    threshold_percent = 1.0
    spend_basis       = "FORECASTED_SPEND" # warns before the money is gone
  }

  all_updates_rule {
    monitoring_notification_channels = [google_monitoring_notification_channel.budget_email.id]
    # Billing admins keep getting the default emails too.
    disable_default_iam_recipients = false
  }
}
