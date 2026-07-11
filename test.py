class People:
    
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def display_info(self):
        print(f"Name: {self.name}, Age: {self.age}")
        

Mengzhong = People("Mengzhong", 28)
Mengzhong.display_info()