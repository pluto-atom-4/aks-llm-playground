import torch
from torch import nn, optim
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
from tqdm import tqdm

def get_dataloaders(batch_size=64):
    transform = transforms.Compose([transforms.ToTensor()])
    train_ds = datasets.MNIST(root="/tmp/data", train=True, download=True, transform=transform)
    return DataLoader(train_ds, batch_size=batch_size, shuffle=True)

class SimpleNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Flatten(),
            nn.Linear(28*28, 128),
            nn.ReLU(),
            nn.Linear(128, 10),
        )

    def forward(self, x):
        return self.net(x)

def train(epochs=1, lr=1e-3, device="cpu"):
    loader = get_dataloaders()
    model = SimpleNet().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)

    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        for images, labels in tqdm(loader, desc=f"Epoch {epoch+1}"):
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            running_loss += loss.item()
        print(f"Epoch {epoch+1} loss: {running_loss/len(loader):.4f}")

    torch.save(model.state_dict(), "mnist_model.pt")
    print("Saved model to mnist_model.pt")

if __name__ == "__main__":
    device = "cuda" if torch.cuda.is_available() else "cpu"
    train(epochs=1, device=device)

