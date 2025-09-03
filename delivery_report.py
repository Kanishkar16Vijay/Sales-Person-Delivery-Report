import frappe
from frappe.utils import getdate
from calendar import monthrange

class DeliveryReport:
    def __init__(self, filters):
        self.filters = frappe._dict(filters or {})
        self.from_month = self.filters.get("from_month", "January")
        self.to_month = self.filters.get("to_month", "December")
        self.from_year = int(self.filters.get("from_year", 2024))
        self.to_year = int(self.filters.get("to_year", 2025))

        self.from_month_num = self.get_month_number(self.from_month)
        self.to_month_num = self.get_month_number(self.to_month)

        self.start_date = getdate(f"{self.from_year}-{self.from_month_num:02d}-01")
        self.end_date = getdate(f"{self.to_year}-{self.to_month_num:02d}-{monthrange(self.to_year, self.to_month_num)[1]}")

        self.month_list = self.get_month_year_range()
        self.columns = ["Sales Person::150"]
        self.dynamic_columns = []
        self.column_totals = []
        self.data = []
        self.result = {}

    @classmethod
    def execute(cls, filters=None):
        return cls(filters).run()

    def run(self):
        self.build_columns()
        self.fetch_data()
        self.build_rows()
        self.sort_data()
        return self.columns, self.data

    def build_columns(self):
        for month, year in self.month_list:
            label = f"{month} {year}"
            self.dynamic_columns.extend([
                f"{label} - On Time::120",
                f"{label} - Delay <= 4 Days::140",
                f"{label} - Delay > 4 Days::140",
                f"{label} - Total::100"
            ])
        self.columns.extend(self.dynamic_columns)
        self.columns.append("Total Deliveries::120")
        self.column_totals = [0] * (len(self.dynamic_columns) + 1)

    def fetch_data(self):
        results = frappe.db.sql("""
            SELECT
                st.sales_person,
                MONTH(so.delivery_date) AS month,
                YEAR(so.delivery_date) AS year,
                CASE 
                    WHEN DATEDIFF(dn.posting_date, so.delivery_date) <= 0 THEN 'on_time'
                    WHEN DATEDIFF(dn.posting_date, so.delivery_date) <= 4 THEN 'delay_le_4'
                    ELSE 'delay_gt_4'
                END AS delay_category,
                COUNT(*) AS count
            FROM `tabDelivery Note` dn
            JOIN `tabDelivery Note Item` dni ON dni.parent = dn.name
            JOIN `tabSales Order` so ON dni.against_sales_order = so.name
            JOIN `tabSales Team` st ON st.parent = so.name
            WHERE dn.docstatus = 1
              AND so.docstatus = 1
              AND so.delivery_date BETWEEN %s AND %s
            GROUP BY st.sales_person, YEAR(so.delivery_date), MONTH(so.delivery_date), delay_category
        """, (self.start_date, self.end_date), as_dict=True)

        for row in results:
            month_label = f"{self.get_month_name(row.month)} {row.year}"
            sp = row.sales_person
            category = row.delay_category
            count = row.count

            self.result.setdefault(sp, {}).setdefault(month_label, {"on_time": 0, "delay_le_4": 0, "delay_gt_4": 0})
            self.result[sp][month_label][category] += count

    def build_rows(self):
        for sp, month_data in self.result.items():
            row = [sp]
            delivery_total = 0
            col_idx = 0

            for month, year in self.month_list:
                label = f"{month} {year}"
                counts = month_data.get(label, {"on_time": 0, "delay_le_4": 0, "delay_gt_4": 0})
                total = sum(counts.values())

                row.extend([counts["on_time"], counts["delay_le_4"], counts["delay_gt_4"], total])

                self.column_totals[col_idx] += counts["on_time"]
                self.column_totals[col_idx + 1] += counts["delay_le_4"]
                self.column_totals[col_idx + 2] += counts["delay_gt_4"]
                self.column_totals[col_idx + 3] += total

                col_idx += 4
                delivery_total += total

            row.append(delivery_total)
            self.column_totals[-1] += delivery_total
            self.data.append(row)


    def sort_data(self):
        sort_order = self.filters.get("sort_order")
        if sort_order in ("Ascending", "Descending"):
            self.data.sort(key=lambda x: x[-1], reverse=(sort_order == "Descending"))

    def get_month_number(self, month_name):
        return {
            "January": 1, "February": 2, "March": 3,
            "April": 4, "May": 5, "June": 6,
            "July": 7, "August": 8, "September": 9,
            "October": 10, "November": 11, "December": 12
        }[month_name]

    def get_month_name(self, month_num):
        return [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ][month_num - 1]

    def get_month_year_range(self):
        months = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        result = []
        from_index = months.index(self.from_month)
        to_index = months.index(self.to_month)
        year, month_idx = self.from_year, from_index

        while year < self.to_year or (year == self.to_year and month_idx <= to_index):
            result.append((months[month_idx], year))
            month_idx += 1
            if month_idx == 12:
                month_idx = 0
                year += 1

        return result

def execute(filters=None):
    return DeliveryReport.execute(filters)