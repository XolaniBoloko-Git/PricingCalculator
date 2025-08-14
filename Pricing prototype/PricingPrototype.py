#!/usr/bin/env python3

"""
Created by: Xolani Boloko
"""

import json
import os
import datetime
from typing import Dict, List, Optional, Union


class DataManager:
    """Handles data persistence using JSON files"""

    def __init__(self, data_dir: str = "calculator_data"):
        self.data_dir = data_dir
        self.ensure_data_directory()
        self.quotes_file = os.path.join(data_dir, "quotes.json")
        self.config_file = os.path.join(data_dir, "config.json")
        self.initialize_default_config()

    def ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def initialize_default_config(self):
        """Initialize default configuration if config file doesn't exist"""
        if not os.path.exists(self.config_file):
            default_config = {
                "experience_levels": {
                    "junior": {
                        "name": "Junior Lawyer",
                        "hourly_rate": 150,
                        "description": "Entry-level legal professional"
                    },
                    "mid": {
                        "name": "Mid-level Lawyer",
                        "hourly_rate": 250,
                        "description": "3-7 years of experience"
                    },
                    "senior": {
                        "name": "Senior Lawyer",
                        "hourly_rate": 400,
                        "description": "7+ years of experience"
                    },
                    "partner": {
                        "name": "Partner",
                        "hourly_rate": 600,
                        "description": "Senior partner level"
                    }
                },
                "modular_services": {
                    "Contract Drafting": {
                        "Standard Employment Contract": 2500,
                        "NDA Template": 500,
                        "Service Agreement": 3000,
                        "Partnership Agreement": 4500,
                        "Terms of Service": 2000
                    },
                    "Compliance Policies": {
                        "Data Privacy Policy (GDPR)": 3500,
                        "Employee Handbook": 4000,
                        "Code of Conduct": 2500,
                        "Anti-Harassment Policy": 1800,
                        "Whistleblower Policy": 2200
                    },
                    "Corporate Documents": {
                        "Articles of Incorporation": 1500,
                        "Bylaws": 2000,
                        "Board Resolutions": 800,
                        "Shareholder Agreements": 5000,
                        "Operating Agreement": 3500
                    },
                    "Intellectual Property": {
                        "Trademark Application Support": 2800,
                        "Copyright Registration": 1500,
                        "IP Assignment Agreement": 2200,
                        "Licensing Agreement": 4200,
                        "Non-Compete Agreement": 2000
                    }
                }
            }
            self.save_json(self.config_file, default_config)

    def load_json(self, filepath: str) -> Dict:
        """Load JSON data from file"""
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_json(self, filepath: str, data: Dict):
        """Save data to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)

    def get_config(self) -> Dict:
        """Get configuration data"""
        return self.load_json(self.config_file)

    def save_config(self, config: Dict):
        """Save configuration data"""
        self.save_json(self.config_file, config)

    def get_quotes(self) -> Dict:
        """Get all quotes"""
        return self.load_json(self.quotes_file)

    def save_quote(self, quote: Dict) -> str:
        """Save a quote and return its ID"""
        quotes = self.get_quotes()
        quote_id = str(len(quotes) + 1)
        quote['id'] = quote_id
        quote['created_at'] = datetime.datetime.now().isoformat()
        quotes[quote_id] = quote
        self.save_json(self.quotes_file, quotes)
        return quote_id


class LegalCalculator:
    """Main calculator class"""

    def __init__(self):
        self.data_manager = DataManager()
        self.config = self.data_manager.get_config()

    def display_header(self):
        """Display application header"""
        print("=" * 60)
        print("                   PRICE CALCULATOR")
        print("=" * 60)
        print()

    def display_menu(self):
        """Display main menu"""
        print("Main Menu:")
        print("1. Create New Quote - Integrated Services")
        print("2. Create New Quote - Modular Services")
        print("3. View Saved Quotes")
        print("4. Manage Configuration")
        print("5. Exit")
        print()

    def get_user_input(self, prompt: str, input_type: type = str,
                      validation_func: Optional[callable] = None) -> Union[str, int, float]:
        """Get validated user input"""
        while True:
            try:
                user_input = input(prompt).strip()
                if user_input.lower() == 'quit':
                    raise KeyboardInterrupt

                if input_type == int:
                    value = int(user_input)
                elif input_type == float:
                    value = float(user_input)
                else:
                    value = user_input

                if validation_func and not validation_func(value):
                    print("Invalid input. Please try again.")
                    continue

                return value

            except ValueError:
                print(f"Please enter a valid {input_type.__name__}.")
            except KeyboardInterrupt:
                print("\nOperation cancelled.")
                return None

    def create_integrated_quote(self):
        """Create a quote for integrated services"""
        print("\n" + "=" * 50)
        print("INTEGRATED LEGAL SERVICES CALCULATOR")
        print("=" * 50)

        # Get client information
        client_name = self.get_user_input("Client name (optional, press Enter to skip): ")
        client_email = self.get_user_input("Client email (optional, press Enter to skip): ")

        print("\nExperience Levels and Hourly Rates:")
        print("-" * 40)
        levels = self.config['experience_levels']
        for key, level in levels.items():
            print(f"{key.upper()}: {level['name']} - ${level['hourly_rate']}/hour")
        print()

        resources = []
        total_cost = 0
        total_hours = 0

        print("Add resources (type 'done' when finished):")
        resource_num = 1

        while True:
            print(f"\nResource #{resource_num}:")

            # Get experience level
            level_choice = self.get_user_input(
                "Experience level (junior/mid/senior/partner) or 'done': "
            ).lower()

            if level_choice == 'done':
                break

            if level_choice not in levels:
                print("Invalid experience level. Please choose from: junior, mid, senior, partner")
                continue

            # Get hours
            hours = self.get_user_input(
                "Number of hours: ",
                float,
                lambda x: x >= 0
            )

            if hours is None:  # User cancelled
                return

            # Calculate cost for this resource
            hourly_rate = levels[level_choice]['hourly_rate']
            resource_cost = hours * hourly_rate

            resource = {
                'experience_level': level_choice,
                'level_name': levels[level_choice]['name'],
                'hourly_rate': hourly_rate,
                'hours': hours,
                'cost': resource_cost
            }

            resources.append(resource)
            total_cost += resource_cost
            total_hours += hours

            print(f"Resource added: {resource['level_name']}, {hours} hours, ${resource_cost:,.2f}")
            resource_num += 1

        if not resources:
            print("No resources added. Quote cancelled.")
            return

        # Display quote summary
        self.display_integrated_quote_summary(resources, total_cost, total_hours)

        # Save quote
        quote = {
            'type': 'integrated',
            'client_name': client_name,
            'client_email': client_email,
            'resources': resources,
            'total_cost': total_cost,
            'total_hours': total_hours
        }

        save_quote = self.get_user_input("Save this quote? (y/n): ").lower()
        if save_quote == 'y':
            quote_id = self.data_manager.save_quote(quote)
            print(f"Quote saved with ID: {quote_id}")

        print("\nPress Enter to continue...")
        input()

    def display_integrated_quote_summary(self, resources: List[Dict],
                                         total_cost: float, total_hours: float):
        """Display integrated quote summary"""
        print("\n" + "=" * 60)
        print("QUOTE SUMMARY")
        print("=" * 60)

        print(f"{'Experience Level':<20} {'Rate':<10} {'Hours':<8} {'Cost':<12}")
        print("-" * 60)

        for resource in resources:
            print(f"{resource['level_name']:<20} "
                  f"${resource['hourly_rate']:<9} "
                  f"{resource['hours']:<8} "
                  f"${resource['cost']:>11,.2f}")

        print("-" * 60)
        print(f"{'TOTAL':<20} {'':<10} {total_hours:<8} ${total_cost:>11,.2f}")
        print("=" * 60)

    def create_modular_quote(self):
        """Create a quote for modular services"""
        print("\n" + "=" * 50)
        print("MODULAR SERVICES CALCULATOR")
        print("=" * 50)

        # Get client information
        client_name = self.get_user_input("Client name (optional, press Enter to skip): ")
        client_email = self.get_user_input("Client email (optional, press Enter to skip): ")

        selected_services = []
        total_cost = 0

        modular_services = self.config['modular_services']

        for category, services in modular_services.items():
            print(f"\n{category.upper()}:")
            print("-" * 40)

            for i, (service_name, price) in enumerate(services.items(), 1):
                print(f"{i}. {service_name} - ${price:,}")

            print(f"{len(services) + 1}. Skip this category")

            while True:
                choice = self.get_user_input(
                    f"\nSelect services from {category} (comma-separated numbers or 'skip'): "
                )

                if choice is None:  # User cancelled
                    return

                if choice.lower() == 'skip':
                    break

                try:
                    # Parse comma-separated choices
                    choices = [int(x.strip()) for x in choice.split(',') if x.strip()]
                    service_list = list(services.items())

                    valid_choices = True
                    for choice_num in choices:
                        if choice_num < 1 or choice_num > len(service_list):
                            print(f"Invalid choice: {choice_num}")
                            valid_choices = False
                            break

                    if not valid_choices:
                        continue

                    # Add selected services
                    for choice_num in choices:
                        if choice_num <= len(service_list):
                            service_name, price = service_list[choice_num - 1]
                            selected_services.append({
                                'category': category,
                                'name': service_name,
                                'price': price
                            })
                            total_cost += price
                            print(f"Added: {service_name} - ${price:,}")

                    break

                except ValueError:
                    print("Please enter valid numbers separated by commas.")

        if not selected_services:
            print("No services selected. Quote cancelled.")
            return

        # Display quote summary
        self.display_modular_quote_summary(selected_services, total_cost)

        # Save quote
        quote = {
            'type': 'modular',
            'client_name': client_name,
            'client_email': client_email,
            'services': selected_services,
            'total_cost': total_cost
        }

        save_quote = self.get_user_input("Save this quote? (y/n): ").lower()
        if save_quote == 'y':
            quote_id = self.data_manager.save_quote(quote)
            print(f"Quote saved with ID: {quote_id}")

        print("\nPress Enter to continue...")
        input()

    def display_modular_quote_summary(self, services: List[Dict], total_cost: float):
        """Display modular quote summary"""
        print("\n" + "=" * 70)
        print("QUOTE SUMMARY")
        print("=" * 70)

        current_category = None
        for service in services:
            if service['category'] != current_category:
                current_category = service['category']
                print(f"\n{current_category.upper()}:")
                print("-" * 50)

            print(f"  {service['name']:<45} ${service['price']:>8,}")

        print("=" * 70)
        print(f"{'TOTAL':<45} ${total_cost:>8,}")
        print("=" * 70)

    def view_quotes(self):
        """View all saved quotes"""
        quotes = self.data_manager.get_quotes()

        if not quotes:
            print("\nNo saved quotes found.")
            print("\nPress Enter to continue...")
            input()
            return

        print("\n" + "=" * 60)
        print("SAVED QUOTES")
        print("=" * 60)

        for quote_id, quote in quotes.items():
            print(f"\nQuote ID: {quote_id}")
            print(f"Type: {quote['type'].title()}")
            print(f"Created: {quote.get('created_at', 'Unknown')}")

            if quote.get('client_name'):
                print(f"Client: {quote['client_name']}")

            print(f"Total Cost: ${quote['total_cost']:,.2f}")

            if quote['type'] == 'integrated':
                print(f"Total Hours: {quote.get('total_hours', 0)}")
                print(f"Resources: {len(quote.get('resources', []))}")
            else:
                print(f"Services: {len(quote.get('services', []))}")

            print("-" * 40)

        # Option to view detailed quote
        while True:
            choice = self.get_user_input(
                "\nEnter quote ID for details, or 'back' to return to main menu: "
            )

            if choice is None or choice.lower() == 'back':
                break

            if choice in quotes:
                self.display_quote_detail(quotes[choice])
                break
            else:
                print("Quote ID not found.")

    def display_quote_detail(self, quote: Dict):
        """Display detailed quote information"""
        print("\n" + "=" * 70)
        print(f"QUOTE DETAILS - ID: {quote['id']}")
        print("=" * 70)

        print(f"Type: {quote['type'].title()}")
        print(f"Created: {quote.get('created_at', 'Unknown')}")

        if quote.get('client_name'):
            print(f"Client: {quote['client_name']}")

        if quote.get('client_email'):
            print(f"Email: {quote['client_email']}")

        if quote['type'] == 'integrated':
            print(f"\nTotal Hours: {quote.get('total_hours', 0)}")
            print(f"Total Resources: {len(quote.get('resources', []))}")

            print(f"\n{'Experience Level':<20} {'Rate':<10} {'Hours':<8} {'Cost':<12}")
            print("-" * 60)

            for resource in quote.get('resources', []):
                print(f"{resource['level_name']:<20} "
                      f"${resource['hourly_rate']:<9} "
                      f"{resource['hours']:<8} "
                      f"${resource['cost']:>11,.2f}")

        else:  # modular
            print(f"\nTotal Services: {len(quote.get('services', []))}")

            current_category = None
            for service in quote.get('services', []):
                if service['category'] != current_category:
                    current_category = service['category']
                    print(f"\n{current_category.upper()}:")
                    print("-" * 50)

                print(f"  {service['name']:<45} ${service['price']:>8,}")

        print("=" * 70)
        print(f"{'TOTAL COST':<45} ${quote['total_cost']:>8,.2f}")
        print("=" * 70)

        print("\nPress Enter to continue...")
        input()

    def manage_configuration(self):
        """Manage application configuration"""
        while True:
            print("\n" + "=" * 40)
            print("CONFIGURATION MANAGEMENT")
            print("=" * 40)
            print("1. View Current Rates")
            print("2. Update Hourly Rates")
            print("3. View Modular Services")
            print("4. Add Modular Service")
            print("5. Back to Main Menu")

            choice = self.get_user_input("Select option (1-5): ")

            if choice == '1':
                self.view_rates()
            elif choice == '2':
                self.update_rates()
            elif choice == '3':
                self.view_modular_services()
            elif choice == '4':
                self.add_modular_service()
            elif choice == '5':
                break
            else:
                print("Invalid choice. Please select 1-5.")

    def view_rates(self):
        """View current hourly rates"""
        print("\nCurrent Hourly Rates:")
        print("-" * 40)

        levels = self.config['experience_levels']
        for key, level in levels.items():
            print(f"{level['name']}: ${level['hourly_rate']}/hour")
            print(f"  Description: {level['description']}")
            print()

        print("Press Enter to continue...")
        input()

    def update_rates(self):
        """Update hourly rates"""
        levels = self.config['experience_levels']

        print("\nUpdate Hourly Rates:")
        print("-" * 30)

        for key, level in levels.items():
            print(f"\nCurrent rate for {level['name']}: ${level['hourly_rate']}/hour")
            new_rate = self.get_user_input(
                f"Enter new rate (or press Enter to keep current): ",
                str
            )

            if new_rate and new_rate.strip():
                try:
                    rate = float(new_rate)
                    if rate >= 0:
                        levels[key]['hourly_rate'] = rate
                        print(f"Updated {level['name']} to ${rate}/hour")
                    else:
                        print("Rate must be non-negative.")
                except ValueError:
                    print("Invalid rate entered.")

        self.data_manager.save_config(self.config)
        print("\nRates updated successfully!")
        print("Press Enter to continue...")
        input()

    def view_modular_services(self):
        """View all modular services"""
        print("\nModular Services:")
        print("-" * 40)

        services = self.config['modular_services']
        for category, service_list in services.items():
            print(f"\n{category.upper()}:")
            for service_name, price in service_list.items():
                print(f"  {service_name}: ${price:,}")

        print("\nPress Enter to continue...")
        input()

    def add_modular_service(self):
        """Add a new modular service"""
        services = self.config['modular_services']
        categories = list(services.keys())

        print("\nAdd New Modular Service:")
        print("-" * 30)

        print("Existing categories:")
        for i, category in enumerate(categories, 1):
            print(f"{i}. {category}")
        print(f"{len(categories) + 1}. Create new category")

        choice = self.get_user_input(
            f"Select category (1-{len(categories) + 1}): ",
            int,
            lambda x: 1 <= x <= len(categories) + 1
        )

        if choice is None:
            return

        if choice <= len(categories):
            category = categories[choice - 1]
        else:
            category = self.get_user_input("Enter new category name: ")
            if not category:
                return
            services[category] = {}

        service_name = self.get_user_input("Enter service name: ")
        if not service_name:
            return

        price = self.get_user_input(
            "Enter service price: ",
            float,
            lambda x: x >= 0
        )

        if price is None:
            return

        services[category][service_name] = price
        self.data_manager.save_config(self.config)

        print(f"\nAdded '{service_name}' to '{category}' for ${price:,.2f}")
        print("Press Enter to continue...")
        input()

    def run(self):
        """Main application loop"""
        try:
            while True:
                os.system('cls' if os.name == 'nt' else 'clear')  # Clear screen
                self.display_header()
                self.display_menu()

                choice = self.get_user_input("Select option (1-5): ")

                if choice == '1':
                    self.create_integrated_quote()
                elif choice == '2':
                    self.create_modular_quote()
                elif choice == '3':
                    self.view_quotes()
                elif choice == '4':
                    self.manage_configuration()
                elif choice == '5':
                    print("\nThank you for using Legal Services Calculator!")
                    break
                else:
                    print("Invalid choice. Please select 1-5.")
                    print("Press Enter to continue...")
                    input()

        except KeyboardInterrupt:
            print("\n\nApplication terminated by user.")
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            print("Press Enter to continue...")
            input()


def main():
    """Entry point of the application"""
    calculator = LegalCalculator()
    calculator.run()


if __name__ == "__main__":
    main()