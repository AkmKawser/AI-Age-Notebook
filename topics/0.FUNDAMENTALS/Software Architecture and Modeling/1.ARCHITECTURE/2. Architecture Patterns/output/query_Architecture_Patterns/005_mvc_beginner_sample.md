# 1. Model-View-Controller (MVC)

**In one line:** MVC splits an application into three parts: one holds the data and rules, one shows them, and one handles what the user does.

## Before you start: the basics

- **Application:** a program that people use, such as a shopping website.
- **User interface (UI):** what the user sees and touches, such as pages, buttons and forms.
- **Business rules:** the decisions the application must always follow. Example: an order cannot be placed if the item is out of stock.
- **Data:** the facts the application remembers, such as products, prices and orders.
- **Architecture pattern:** a proven way of arranging the parts of a program so that a common problem is solved.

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

## Going deeper

- **Direction of knowledge:** the controller knows the model and the view. The model knows neither. This is why the model can be reused and tested alone.
- **Two styles:** in classic desktop MVC the view watches the model and refreshes itself. In web MVC the controller hands data to a template, which builds the page once per request.
- **Fat controller:** the most common mistake is putting rules and database code in the controller. Keep controllers thin and move rules into the model or a service used by the model layer.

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
