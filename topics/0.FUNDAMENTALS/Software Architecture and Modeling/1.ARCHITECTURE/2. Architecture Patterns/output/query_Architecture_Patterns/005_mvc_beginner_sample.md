# 1. Model-View-Controller (MVC)

**In one line:** MVC splits an application into three parts: one holds the data and rules, one shows them, and one handles what the user does.

## Where will you use MVC as a software engineer?

You will meet MVC mainly when you build an application that receives user actions, works with data and shows a result. Many web frameworks already set it up for you.

| Framework | Language | Where the three parts live |
|---|---|---|
| Spring Web MVC | Java | Controller classes, service and entity classes, Thymeleaf templates |
| ASP.NET Core MVC | C# | Controllers, Models and Views folders |
| Ruby on Rails | Ruby | app/controllers, app/models, app/views |
| Laravel | PHP | app/Http/Controllers, app/Models, resources/views |
| Django (calls it MVT) | Python | views.py acts as the controller, templates act as the view, models.py is the model |
| Express or NestJS | JavaScript, TypeScript | Express leaves the structure to you; NestJS provides controllers and services |

**Typical jobs where you apply it:**

- An online shop: product pages, cart and checkout.
- An admin dashboard: listing, adding and editing records.
- A school or hospital management system: forms, rules and reports.
- A REST API: the controller receives the request and the JSON reply plays the role of the view.

**How to recognise it in a project:** look for folders or class names containing controller, model and view or template.

**Where it is usually not the main choice:** front-end libraries such as React are component based, and small scripts or background jobs have no screen to separate.

## Before you start: the basics

- **Application:** a program that people use, such as a shopping website.
- **User interface (UI):** what the user sees and touches, such as pages, buttons and forms.
- **Business rules:** the decisions the application must always follow. Example: an order cannot be placed if the item is out of stock.
- **Data:** the facts the application remembers, such as products, prices and orders.
- **Architecture pattern:** a proven way of arranging the parts of a program so that a common problem is solved.

- **Request and response:** the browser asks for something (request) and the server replies (response).
- **Database:** where the application saves data so that it survives a restart.
- **Framework:** ready-made code that gives your project a structure, so you fill in your own parts.
- **Route:** a rule that says which code handles which address, for example /orders.

## The problem

Imagine one file that draws the order page, checks the stock, calculates the price and saves the order. It works at first. Later:

- A designer changes the button layout and accidentally breaks the price calculation.
- A mobile app needs the same price rules, but they are buried inside web page code.
- Testing one rule means opening the whole screen.

The root cause is that **how it looks** and **what it decides** are mixed together.

## Real-life analogy

| In a restaurant | In MVC | Its job |
|---|---|---|
| Menu and served plate | View | Shows things to the customer |
| Waiter | Controller | Takes the request and passes it on |
| Chef and recipe rules | Model | Does the real work correctly |

The waiter does not cook, and the chef does not take orders at the table.

## The three parts

| Part | What it does | What it must not do |
|---|---|---|
| Model | Holds data and enforces business rules | Know anything about screens |
| View | Displays the data | Decide business rules |
| Controller | Receives input, calls the model, picks the view | Contain heavy business logic |

![MVC parts and how they talk](images/13-mvc-parts.svg)

---

## Each part in detail

### Model

The model is the knowledge of your application. In a shop it knows what an order is, how the total is calculated and when an order is not allowed. A good test: if you replaced the website with a mobile app, the model should not need to change. In real projects the model side often contains several classes: entities that hold data, services that apply rules, and repositories that talk to the database.

### View

The view turns data into something a person or program can read: an HTML page, a mobile screen or JSON. It may decide how to show things, such as colouring an unpaid order red. It should not decide whether the order is allowed.

### Controller

The controller is the traffic officer. It reads the input, checks that it is in the right form, asks the model to act and picks the reply. A healthy controller method is short.

## How it works, step by step

Example: a user presses **Place Order**.

1. The browser sends the order to the server.
2. The controller receives it and reads the item and quantity.
3. The controller asks the model to create the order.
4. The model checks the rules, such as stock, and saves the order.
5. The controller chooses the confirmation view and gives it the order.
6. The view builds the page, and the user sees "Order confirmed".

![Place order sequence](images/14-mvc-sequence.svg)

---

## See it in code

A shortened Java Spring example of the same Place Order action. It leaves out imports and the other classes.

```
@Controller
class OrderController {
    private final OrderService orders;   // model side

    OrderController(OrderService orders) { this.orders = orders; }

    @PostMapping("/orders")
    String place(@RequestParam long itemId, @RequestParam int quantity, Model data) {
        Order order = orders.create(itemId, quantity);  // rules run here
        data.addAttribute("order", order);
        return "order-confirmation";                    // name of the view
    }
}
```

- The controller does not check the stock itself. OrderService does.
- The word Model in the method parameters is a Spring container for passing data to the view. It is not the whole model of MVC.

## Going deeper

- **Direction of knowledge:** the controller knows the model and the view. The model knows neither. This is why the model can be reused and tested alone.
- **Two styles:** in classic desktop MVC the view watches the model and refreshes itself. In web MVC the controller hands data to a template, which builds the page once per request.
- **Fat controller:** the most common mistake is putting rules and database code in the controller. Keep controllers thin and move rules into the model or a service used by the model layer.

## Common beginner mistakes

| Mistake | Why it hurts | Better way |
|---|---|---|
| Rules written in the controller | Other screens cannot reuse them | Move them to the model side |
| Database queries in the view | Pages become slow and hard to change | Give the view ready data |
| Model that builds HTML | It cannot serve a mobile app | Return plain data |
| One huge controller | Hard to read and test | One controller per topic |

## MVC and its close relatives

| Pattern | Main difference | Often seen in |
|---|---|---|
| MVC | Controller receives input and picks the view | Server-side web frameworks |
| MVP | A presenter tells a passive view what to show | Older Android and desktop apps |
| MVVM | The screen updates automatically through data binding | WPF, modern Android |

## When to use it

- **Use it** for websites and applications with several screens and real rules, especially when more than one person works on them.
- **Avoid it** for a tiny script or a single static page, where three layers add work without benefit.

## Trade-offs and tools

| You gain | You pay |
|---|---|
| Screens can change without touching rules | More files to write and follow |
| Rules can be tested without a screen | Controllers can grow too large |
| Designers and developers can work in parallel | Too much structure for very small apps |

**Real tools:** Spring Web MVC (Java), Ruby on Rails, ASP.NET Core MVC, Laravel (PHP).

## Check yourself

1. Which part should reject an order for an out-of-stock item?
2. Why should the model not know about screens?

**Answers:** 1. The model, because it owns the business rules. 2. So that it can be reused and tested without any screen.

*Source: written in the agent's own words from general knowledge, building on section 2.1 of your "2. Architecture Pattens" tab.*
