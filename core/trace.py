class TraceSteps:
    def __init__(self, cipher_name):
        self.cipher_name = cipher_name
        self.steps = []

    def add(self, title, detail):
        step_number = len(self.steps) + 1
        self.steps.append({
            "step": step_number,
            "title": title,
            "detail": detail,
        })
    def display(self):
        print(f"=== {self.cipher_name} Trace ===")
        for item in self.steps:
            print(f"Step {item['step']}: {item['title']} -> {item['detail']}")