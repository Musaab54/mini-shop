const productsContainer = document.getElementById("products");

fetch("/api/products")
    .then(response => response.json())
    .then(products => {

        products.forEach(product => {

            const productElement = document.createElement("div");

            productElement.innerHTML = `
  		  <h3>
     	              <a href="/product/${product.id}">
                          ${product.name}
      		      </a>
   		  </h3>

    		  <p>Price: $${product.price}</p>
	    `;

            productsContainer.appendChild(productElement);
        });

    });
