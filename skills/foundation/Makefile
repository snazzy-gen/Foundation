# Default Python executable
PYTHON ?= python3

.PHONY: setup run clean help

# Default: Runs the setup script
setup:
	@$(PYTHON) scripts/setup.py

# Launch the app
run:
	@uvicorn app.main:app --reload

# Clean the volumes (DANGER: Deletes database!)
clean:
	@echo "WARNING: This will delete the database at volumes/data/app.db"
	@read -p "Are you sure? [y/N] " ans && if [ "$$ans" = "y" ]; then \
		rm -rf volumes/data/app.db; \
		echo "Database wiped."; \
	else \
		echo "Aborted."; \
	fi

# Help command
help:
	@echo "FOUNDATION v3.1.0 Commands:"
	@echo "  make setup  - Run the environment initializer"
	@echo "  make run    - Start the development server"
	@echo "  make clean  - Reset the database"