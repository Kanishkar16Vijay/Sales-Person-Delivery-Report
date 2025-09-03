frappe.query_reports["Delivery Report"] = {
    filters: [
        {
            fieldname: "from_year",
            label: "From Year",
            fieldtype: "Int",
            default: 2024,
            reqd: 1
        },
        {
            fieldname: "to_year",
            label: "To Year",
            fieldtype: "Int",
            default: 2025,
            reqd: 1
        },
        {
            fieldname: "from_month",
            label: "From Month",
            fieldtype: "Select",
            options: [
                "January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November", "December"
            ],
            default: "January",
            reqd: 1
        },
        {
            fieldname: "to_month",
            label: "To Month",
            fieldtype: "Select",
            options: [
                "January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November", "December"
            ],
            default: "December",
            reqd: 1
        }
    ],


};