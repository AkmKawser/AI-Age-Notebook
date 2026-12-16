# 1. Model-View-Controller (MVC)

**In one line:** MVC splits an application into three parts: one holds the data and rules, one shows them, and one handles what the user does.

## Where does MVC fit in system design?

System design is decided level by level, from the whole system down to single classes. MVC belongs to level 3: you use it after you know which applications you are building, and before you write the individual classes.

| Design level | What you decide there | Examples |
|---|---|---|
| 1. Requirements | What the system must do, and for how many users | Place orders; 10,000 visitors a day |
| 2. High-level design | Which applications, databases and servers exist, and how they talk | Monolith or microservices, load balancer, cache |
| **3. Application architecture (you are here)** | How the code inside one application is organised | MVC, layered, hexagonal |
| 4. Low-level design | How single classes and objects work together | Strategy, Factory, Observer |

**You work with MVC when:** you start a new web application, add a feature or page to one, or review where a piece of code should live.

**What MVC does not decide:** how many servers you need, which database to use, or how to handle more traffic. Those belong to level 2.

**Example:** in an online shop, level 2 says there is one web application and one database. Level 3 says that inside the web application, the order screen is handled by a controller, a model and a view.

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

## What MVC really means

MVC is not a library you install. It is a decision about where each piece of code should live. Whenever you write a line of code in a web application, you can ask three questions. Is this line about showing something? Then it belongs to the view. Is it about understanding what the user wants? Then it belongs to the controller. Is it about the truth of the business, such as what is allowed and how a value is calculated? Then it belongs to the model.

The idea is called separation of concerns. A concern is one kind of worry. How a page looks is one worry, and how a discount is calculated is a different worry. They change for different reasons and are often changed by different people, so keeping them apart means that a change in one is less likely to break the other.

MVC is old. Trygve Reenskaug described it in the late 1970s while working with the Smalltalk language at Xerox PARC, for desktop programs. Web frameworks later adapted it, which is why web MVC behaves a little differently from the original.

## The problem

Imagine one file that draws the order page, checks the stock, calculates the price and saves the order. It works at first. Later:

- A designer changes the button layout and accidentally breaks the price calculation.
- A mobile app needs the same price rules, but they are buried inside web page code.
- Testing one rule means opening the whole screen.

The root cause is that **how it looks** and **what it decides** are mixed together.

## The same problem, in more detail

Suppose your first version of the Place Order page is a single file. At the top it reads the form. In the middle it opens the database, reads the stock, multiplies price by quantity and adds tax. At the bottom it prints HTML. For one developer and one page, this is quick.

Now the shop grows. The cart page also needs the total, so you copy the calculation. The mobile app needs it too, so you copy it again. One day the tax rate changes. You update two copies and forget the third. Customers now see one price in the app and another on the website. The bug did not come from difficult mathematics. It came from the same rule living in three places.

With MVC the calculation lives once, in the model. The website controller and the mobile app controller both ask the same model. Changing the tax rate means changing one place.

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

![MVC parts and how they talk](images/15-mvc-parts-colour.svg)

---

## Each part in detail

### Model

The model is the knowledge of your application. In a shop it knows what an order is, how the total is calculated and when an order is not allowed. A good test: if you replaced the website with a mobile app, the model should not need to change. In real projects the model side often contains several classes: entities that hold data, services that apply rules, and repositories that talk to the database.

### View

The view turns data into something a person or program can read: an HTML page, a mobile screen or JSON. It may decide how to show things, such as colouring an unpaid order red. It should not decide whether the order is allowed.

### Controller

The controller is the traffic officer. It reads the input, checks that it is in the right form, asks the model to act and picks the reply. A healthy controller method is short.

## How the parts cooperate

The three parts are not equals who all talk freely. The direction matters. The controller depends on the model, because it must call it. The view depends on the data it is asked to show. The model depends on neither of them. If you open a model class and find words like button, page, HTML or HTTP request, something has leaked into the wrong place.

A useful way to check your design is to imagine replacing one part. Replacing the view, for example turning an HTML page into JSON for a mobile app, should leave the model untouched. Replacing the controller, for example accepting orders from a command line tool instead of a browser, should also leave the model untouched. If the model has to change in either case, the separation is not clean.

## How it works, step by step

Example: a user presses **Place Order**.

1. The browser sends the order to the server.
2. The controller receives it and reads the item and quantity.
3. The controller asks the model to create the order.
4. The model checks the rules, such as stock, and saves the order.
5. The controller chooses the confirmation view and gives it the order.
6. The view builds the page, and the user sees "Order confirmed".

![Place order sequence](images/16-mvc-sequence-colour.svg)

---

## What happens inside a web framework

When you press Place Order, more happens than the six steps above show. Here is the longer journey in Spring Web MVC. Other frameworks follow a similar idea with different names.

First, the browser sends an HTTP request: the method POST, the address /orders, and the form values. Second, one central component of Spring, called DispatcherServlet, receives every request. It is a front controller: a single entrance that decides who should handle what. Third, it looks at the address and the method and finds your controller method. Fourth, it converts the text from the form into Java values, such as a number for the quantity.

Fifth, your controller method runs and calls the service. The service checks the stock, calculates the total and asks a repository to save the order. Sixth, the controller returns the name of a view. Seventh, Spring finds the template with that name, fills it with the data and sends the finished HTML back to the browser.

You write only a few of these pieces yourself: the controller, the model classes and the template. The framework does the routing and the conversion for you. This is why beginners often use MVC for months without noticing it.

## Where the service and repository fit

Many beginners ask: if there are only three parts, what are service and repository? They are not a fourth and fifth letter. They are subdivisions of the model side. An entity describes a thing, such as an Order with its items and total. A service performs a business action, such as placing an order, which may involve several entities. A repository saves and loads entities, so that the rest of the code does not need to write database queries.

For a small application one class per topic may be enough. As rules grow, this split keeps each class small and easy to test.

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

## Understanding the code line by line

The annotation @Controller tells Spring that this class handles web requests. The field orders holds the service, and the constructor receives it from outside instead of creating it. This is called dependency injection, and it lets a test pass in a fake service.

The annotation @PostMapping connects the method to POST requests for /orders. Each @RequestParam takes one value from the form. The call orders.create is the only line where business work happens, and it happens outside the controller. The call data.addAttribute hands the result to the view. The returned text is not shown to the user; it is the name of the template to use.

## What if something goes wrong?

Suppose the item is out of stock. The service should refuse the order, usually by returning a failure result or raising an error with a clear meaning. The controller then chooses a different view, such as the order form with a message. Notice the division of work: the model decides that the order is not allowed, the controller decides which reply to give, and the view decides how the message looks.

Input checking also has two levels. The controller checks the form of the input, for example that quantity is a number. The model checks the meaning, for example that enough items are in stock.

## Testing each part

Because the model knows nothing about screens, you can test it by calling its methods directly: create an order for more items than exist and confirm that it is refused. A controller test uses a fake service and checks that the right view name comes back. A view is usually checked by looking at the page or with browser tests, which are slower. The clearer the separation, the more of your rules you can test quickly.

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

## Questions an interviewer may ask

### Is MVC an architecture pattern or a design pattern?

You will find both descriptions. It organises the presentation side of an application, so it is usually classed as an architecture pattern for the user interface. Internally it often uses design patterns.

### Is MVC the same as three-tier or layered architecture?

No. Layered architecture divides the whole application into layers such as presentation, business and data, where a request passes down through them. MVC mainly describes how the presentation side cooperates with the model. A real application often uses both.

### Does a REST API have a view?

There is no page, but the shape of the JSON reply plays the same role: it is how the result is presented to whoever asked.

## Check yourself

1. Which part should reject an order for an out-of-stock item?
2. Why should the model not know about screens?

**Answers:** 1. The model, because it owns the business rules. 2. So that it can be reused and tested without any screen.

*Source: written in the agent's own words from general knowledge, building on section 2.1 of your "2. Architecture Pattens" tab.*
