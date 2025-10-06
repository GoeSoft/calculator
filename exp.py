from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

class MainApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.history = []  # Хранение истории операций
        
    def build(self):
        self.operators = ["/", "*", "+", "-"]
        self.last_was_operator = None
        self.last_button = None
        main_layout = BoxLayout(orientation="vertical")
        
        self.solution = TextInput(
            multiline=False, readonly=True, halign="right", font_size=55
        )
        main_layout.add_widget(self.solution)
        
        # Дополнительные операции: возведение в степень, квадратный корень, проценты
        extra_buttons = [
            ["^", "√", "%", "C"],
            ["7", "8", "9", "/"],
            ["4", "5", "6", "*"],
            ["1", "2", "3", "-"],
            [".", "0", "H", "+"],
        ]
        
        for row in extra_buttons:
            h_layout = BoxLayout()
            for label in row:
                button = Button(
                    text=label,
                    pos_hint={"center_x": 0.5, "center_y": 0.5},
                )
                button.bind(on_press=self.on_button_press)
                h_layout.add_widget(button)
            main_layout.add_widget(h_layout)

        equals_button = Button(
            text="=", pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        equals_button.bind(on_press=self.on_solution)
        main_layout.add_widget(equals_button)

        return main_layout

    def on_button_press(self, instance):
        current = self.solution.text
        button_text = instance.text

        if button_text == "C":
            # Очистка виджета с решением
            self.solution.text = ""
            self.last_was_operator = False
            self.last_button = None
        elif button_text == "H":
            # Показать историю
            self.show_history()
        elif button_text == "^":
            # Возведение в степень
            if current and not self.last_was_operator:
                new_text = current + "**"
                self.solution.text = new_text
                self.last_button = "^"
                self.last_was_operator = True
        elif button_text == "√":
            # Квадратный корень
            if current:
                # Добавляем sqrt(выражение)
                new_text = f"({current})**0.5"
                self.solution.text = new_text
                self.last_button = "√"
                self.last_was_operator = False
            else:
                # Если пусто, просто добавляем корень из 0
                self.solution.text = "(0)**0.5"
                self.last_button = "√"
                self.last_was_operator = False
        elif button_text == "%":
            # Проценты - делим на 100
            if current:
                try:
                    # Пытаемся вычислить текущее значение и разделить на 100
                    value = eval(current)
                    new_text = str(value / 100)
                    self.solution.text = new_text
                    self.last_button = "%"
                    self.last_was_operator = False
                except:
                    # Если ошибка, просто добавляем /100
                    new_text = f"({current})/100"
                    self.solution.text = new_text
                    self.last_button = "%"
                    self.last_was_operator = False
            else:
                self.solution.text = "0"
                self.last_button = "%"
                self.last_was_operator = False
        else:
            if current and (
                self.last_was_operator and button_text in self.operators):
                # Не добавляйте два оператора подряд, рядом друг с другом
                return
            elif current == "" and button_text in self.operators:
                # Первый символ не может быть оператором
                return
            else:
                new_text = current + button_text
                self.solution.text = new_text
        self.last_button = button_text
        self.last_was_operator = self.last_button in self.operators or self.last_button in ["^"]

    def on_solution(self, instance):
        text = self.solution.text
        if text:
            try:
                # Заменяем ^ на ** для корректной оценки
                expression = text.replace("^", "**")
                solution = str(eval(expression))
                # Сохраняем в историю
                self.add_to_history(f"{text} = {solution}")
                self.solution.text = solution
            except Exception as e:
                self.solution.text = "Ошибка"

    def add_to_history(self, entry):
        """Добавляет запись в историю (максимум 5 записей)"""
        self.history.insert(0, entry)
        if len(self.history) > 5:
            self.history.pop()

    def show_history(self):
        """Показывает историю операций во всплывающем окне"""
        if not self.history:
            history_text = "История пуста"
        else:
            history_text = "\n".join(self.history)
        
        # Создаем содержимое для всплывающего окна
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Добавляем прокрутку для длинной истории
        scroll_view = ScrollView(size_hint=(1, 0.8))
        history_label = Label(
            text=history_text,
            size_hint_y=None,
            halign='center',
            valign='top'
        )
        history_label.bind(texture_size=history_label.setter('size'))
        scroll_view.add_widget(history_label)
        
        content.add_widget(scroll_view)
        
        # Кнопка закрытия
        close_button = Button(
            text="Закрыть",
            size_hint=(1, 0.2),
            background_color=(0.3, 0.6, 1, 1)
        )
        
        popup = Popup(
            title='История операций',
            content=content,
            size_hint=(0.8, 0.6),
            auto_dismiss=False
        )
        
        close_button.bind(on_press=popup.dismiss)
        content.add_widget(close_button)
        
        popup.open()


if __name__ == "__main__":
    app = MainApp()
    app.run()