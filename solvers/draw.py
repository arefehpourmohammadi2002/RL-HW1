import turtle

class BipGraphDrawer:
    def __init__(self, n_left, n_right, node_adj, edge_weights):
        self.screen = turtle.Screen()
        self.screen.tracer(0)
        
        self.n_right = n_right
        self.n_left = n_left
        self.node_adj = node_adj
        self.edge_weights = edge_weights
        self.t = turtle.Turtle()
        self.t.hideturtle()
        self.radius_left = min(30, 600 // self.n_left)
        self.radius_right = min(30, 600 // self.n_right)

    def draw_left_nodes(self):

        distance = (600 - (2*self.radius_left*self.n_left))  / (self.n_left-1)
        print("distance:", distance)
    

        if self.n_left % 2 == 1:
            self.t.penup()
            self.t.goto(self.radius_right-200, -30)  
            self.t.pendown() 
            self.t.circle(self.radius_right)
            upper_position = self.radius_left + distance
            lower_position = -self.radius_left - distance - 2*self.radius_left 
            self.n_left -= 1
        else:
            self.t.penup()
            self.t.goto(self.radius_right-200, +distance//2) 
            self.t.pendown() 
            self.t.circle(self.radius_right)

            self.t.penup()
            self.t.goto(self.radius_right-200, -distance//2-2*self.radius_left)  
            self.t.pendown() 
            self.t.circle(self.radius_right)
            upper_position = 2*self.radius_left + distance//2 + distance
            lower_position = -2*self.radius_left - distance//2 - distance - 2*self.radius_left
            self.n_left -= 2
        
        i = self.n_left
        while i >= 1:
            self.t.penup()
            self.t.goto(self.radius_right-200, upper_position)  
            self.t.pendown()
            upper_position += (self.radius_left*2 + distance)
            self.t.circle(self.radius_right)

            self.t.penup()
            self.t.goto(self.radius_right-200, lower_position)  
            self.t.pendown()
            lower_position -= (self.radius_left*2 + distance)
            self.t.circle(self.radius_right)

            i -= 2

    def draw_right_nodes(self):

        distance = (600 - (2*self.radius_right*self.n_right))  / (self.n_right-1)
        print("distance:", distance)
    

        if self.n_right % 2 == 1:
            self.t.penup()
            self.t.goto(self.radius_right+150, -30)  
            self.t.pendown() 
            self.t.circle(self.radius_right)
            upper_position = self.radius_right + distance
            lower_position = -self.radius_right - distance - 2*self.radius_right 
            self.n_right -= 1
        else:
            self.t.penup()
            self.t.goto(self.radius_right+150, +distance//2) 
            self.t.pendown() 
            self.t.circle(self.radius_right)

            self.t.penup()
            self.t.goto(self.radius_right+150, -distance//2-2*self.radius_right)  
            self.t.pendown() 
            self.t.circle(self.radius_right)
            upper_position = 2*self.radius_right + distance//2 + distance
            lower_position = -2*self.radius_right - distance//2 - distance - 2*self.radius_right
            self.n_right -= 2
        
        i = self.n_right
        while i >= 1:
            self.t.penup()
            self.t.goto(self.radius_right+150, upper_position)  
            self.t.pendown()
            upper_position += (self.radius_right*2 + distance)
            self.t.circle(self.radius_right)

            self.t.penup()
            self.t.goto(self.radius_right+150, lower_position)  
            self.t.pendown()
            lower_position -= (self.radius_right*2 + distance)
            self.t.circle(self.radius_right)

            i -= 2


    
    def lets_draw_bip_graph(self):
        self.draw_left_nodes()
        self.draw_right_nodes()
        self.screen.update()

test = BipGraphDrawer(5, 8, [3], [3])
test.lets_draw_bip_graph()
turtle.done()